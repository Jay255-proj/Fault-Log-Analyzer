from ninja import NinjaAPI, Router
from django.http import HttpRequest
from typing import Optional
from . import services
from django.conf import settings
from .schemas import LoginIn, LoginOut, ChatIn, ChatOut, HistoryOut, ErrorResponse
from .models import APIKey
from .services import get_or_create_session, deepseek_r1_api_call, get_cached_reply, set_cached_reply, advanced_ai_analysis 
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

api = NinjaAPI(title="DeepSeek-KAI API", version="0.0.1")

def api_key_auth(request):
    """验证请求头中的API Key"""
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        return None

    try:
        parts = auth_header.strip().split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return None
        key = parts[1]

        api_key = APIKey.objects.get(key=key)
        if not services.validate_api_key(key):
            return None
        return api_key
    except (ValueError, APIKey.DoesNotExist):
        return None

router = Router(auth=api_key_auth)

@api.post("/login", response={200: LoginOut, 400: ErrorResponse, 403: ErrorResponse})
def login(request, data: LoginIn):
    """
    登录接口：使用正确的用户认证
    """
    username = data.username.strip()
    password = data.password.strip()

    if not username or not password:
        return 400, {"error": "用户名和密码不能为空"}

    # 使用正确的认证逻辑
    user = services.authenticate_user(username, password)
    if not user:
        return 403, {"error": "用户名或密码错误"}

    key = services.create_api_key(user)  # 现在传递 User 对象
    logger.info(f"✅ 用户 {username} 登录成功，签发新API Key：{key}")
    return {"api_key": key, "expiry": settings.TOKEN_EXPIRY_SECONDS}

@router.post("/chat", response={200: ChatOut, 401: ErrorResponse, 400: ErrorResponse, 500: ErrorResponse})
def chat(request, data: ChatIn):
    if not request.auth:
        return 401, {"error": "请先登录获取API Key"}

    try:
        session_id = (data.session_id or "default_session").strip()
        user_input = data.user_input.strip()
        if not user_input:
            return 400, {"error": "请输入消息内容"}

        user = request.auth
        session = get_or_create_session(session_id, user)

        pure_context = session.context or ""
        prompt = pure_context + f"用户：{user_input}\n回复："
        logger.info(f"🧠 传递给大模型的prompt：\n{prompt}")

        cached_reply = get_cached_reply(prompt, session_id, user)
        if cached_reply:
            reply = cached_reply
            logger.info(f"💾 命中缓存 (session={session_id})")
        else:
            reply = deepseek_r1_api_call(prompt)
            set_cached_reply(prompt, reply, session_id, user)
            logger.info(f"🪄 模型返回新结果 (session={session_id})")

        session.context += f"用户：{user_input}\n回复：{reply}\n"
        session.save()

        return {
            "reply": reply,
            "timestamp": datetime.now().strftime("%H:%M:%S")
        }

    except Exception as e:
        logger.error(f"❌ Chat接口异常: {e}", exc_info=True)
        return 500, {"error": f"服务器内部错误: {str(e)}"}

@router.get("/history", response={200: HistoryOut, 401: ErrorResponse})
def history(request, session_id: str = "default_session"):
    if not request.auth:
        return 401, {"error": "未认证用户"}

    processed_session_id = (session_id or "default_session").strip()
    session = services.get_or_create_session(processed_session_id, request.auth)
    return {"history": session.context}

@router.delete("/history", response={200: dict, 401: ErrorResponse})
def clear_history(request, session_id: str = "default_session"):
    if not request.auth:
        return 401, {"error": "未认证用户"}

    processed_session_id = (session_id or "default_session").strip()
    session = services.get_or_create_session(processed_session_id, request.auth)
    session.clear_context()
    logger.info(f"🧹 用户 {request.auth} 清空 session={processed_session_id} 历史记录")
    return {"message": "历史记录已清空"}

api.add_router("", router)

# 新增高级分析端点
# @router.post("/advanced-analysis", response={200: ChatOut, 401: ErrorResponse, 400: ErrorResponse, 500: ErrorResponse})
# @router.post("/chat", response={200: ChatOut, 401: ErrorResponse, 400: ErrorResponse, 500: ErrorResponse})
def advanced_analysis(request, data: ChatIn):
    """
    高级分析端点 - 使用智能Prompt工程
    """
    if not request.auth:
        return 401, {"error": "请先登录获取API Key"}

    try:
        session_id = (data.session_id or "default_session").strip()
        user_input = data.user_input.strip()
        if not user_input:
            return 400, {"error": "请输入消息内容"}

        user = request.auth
        session = get_or_create_session(session_id, user)

        logger.info(f"🔍 开始高级分析: {user_input[:100]}...")

        # 直接使用高级分析系统（不依赖上下文）
        reply = advanced_ai_analysis(user_input, use_ollama=False)
        
        # 更新会话上下文
        session.context += f"用户：{user_input}\n回复：{reply}\n"
        session.save()

        logger.info(f"✅ 高级分析完成 (session={session_id})")

        return {
            "reply": reply,
            "timestamp": datetime.now().strftime("%H:%M:%S")
        }

    except Exception as e:
        logger.error(f"❌ 高级分析接口异常: {e}", exc_info=True)
        return 500, {"error": f"高级分析失败: {str(e)}"}
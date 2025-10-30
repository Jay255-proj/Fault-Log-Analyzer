"""
DeepSeek API 服务模块 - 最终修复版本
"""
import logging
import requests
import hashlib
import secrets
import time
from typing import Optional
from django.core.cache import cache
from django.contrib.auth.models import User
from deepseek_api.models import APIKey, ConversationSession

logger = logging.getLogger(__name__)

# ==========================
# API 密钥验证函数
# ==========================
def validate_api_key(api_key: str) -> Optional[APIKey]:
    """验证 API 密钥有效性"""
    try:
        # 直接查询，不使用 select_related（因为 user 是 CharField）
        key_obj = APIKey.objects.get(key=api_key)
        logger.info(f"✅ API 密钥验证成功: {key_obj.user}")
        return key_obj
    except APIKey.DoesNotExist:
        logger.warning(f"❌ API 密钥验证失败: {api_key}")
        return None

def authenticate_user(username: str, password: str) -> Optional[User]:
    """用户认证"""
    try:
        user = User.objects.get(username=username)
        if user.check_password(password):
            logger.info(f"✅ 用户认证成功: {username}")
            return user
        else:
            logger.warning(f"❌ 密码错误: {username}")
            return None
    except User.DoesNotExist:
        logger.warning(f"❌ 用户不存在: {username}")
        return None

def create_api_key(user: User) -> str:
    """为用户创建 API 密钥"""
    # 删除旧的 API 密钥
    APIKey.objects.filter(user=user.username).delete()
    
    # 创建新的 API 密钥
    new_key = secrets.token_urlsafe(32)
    api_key_obj = APIKey.objects.create(
        user=user.username, 
        key=new_key, 
        expiry_time=int(time.time()) + 360000  # 设置过期时间
    )
    
    logger.info(f"🔑 为用户 {user.username} 创建新的 API 密钥")
    return new_key

# ==========================
# 会话管理函数
# ==========================
def get_or_create_session(session_id: str, user: APIKey) -> ConversationSession:
    """获取或创建用户会话"""
    session, created = ConversationSession.objects.get_or_create(
        session_id=session_id,
        user=user,
        defaults={'context': ''}
    )
    logger.info(f"💬 用户 {user.user} {'创建' if created else '加载'} 会话 {session_id}")
    return session

def generate_cache_key(prefix: str) -> str:
    """生成缓存键"""
    return hashlib.md5(prefix.encode()).hexdigest()

def get_cached_reply(prompt: str, session_id: str, user: APIKey) -> Optional[str]:
    """获取缓存的回复"""
    cache_key = generate_cache_key(f"reply:{user.user}:{session_id}:{prompt}")
    return cache.get(cache_key)

def set_cached_reply(prompt: str, reply: str, session_id: str, user: APIKey, timeout=3600):
    """设置缓存回复"""
    cache_key = generate_cache_key(f"reply:{user.user}:{session_id}:{prompt}")
    cache.set(cache_key, reply, timeout)

# ==========================
# Ollama 模型调用函数
# ==========================
def ollama_direct_call(prompt: str, model: str = "deepseek-r1:7b") -> Optional[str]:
    """
    直接调用 Ollama 进行故障分析
    """
    try:
        url = "http://localhost:11434/api/chat"
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "user", 
                    "content": f"""作为系统运维专家，请分析以下故障日志：

故障日志：{prompt}

请按以下结构回复：
## 故障描述
[简要描述故障现象]

## 原因分析  
[分析可能的根本原因]

## 解决方案
[提供具体的解决步骤]

请用中文专业回复。"""
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0.3,
                "top_p": 0.9,
                "max_tokens": 1500
            }
        }
        
        logger.info(f"调用 Ollama 模型: {model}")
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        reply = result.get('message', {}).get('content', '模型返回为空')
        logger.info("✅ Ollama 调用成功")
        return reply
        
    except requests.exceptions.ConnectionError:
        logger.error("无法连接到 Ollama 服务")
        return "❌ 无法连接到本地模型服务，请确保 Ollama 服务已启动 (运行: ollama serve)"
    except requests.exceptions.Timeout:
        logger.error("Ollama 请求超时")
        return "❌ 模型响应超时，请稍后重试"
    except Exception as e:
        logger.error(f"Ollama API 调用失败: {e}")
        return f"❌ 模型调用失败: {str(e)}"

# 设置主要的 API 调用函数
deepseek_r1_api_call = ollama_direct_call

logger.info("✅ 服务模块加载完成（APIKey 模型问题已修复）")

"""
DeepSeek API 服务模块
"""
import logging
import requests
import hashlib
import secrets
import time
import os
from openai import OpenAI
from typing import Optional, List, Dict, Any
from django.core.cache import cache
from django.contrib.auth.models import User
from deepseek_api.models import APIKey, ConversationSession
from datetime import datetime
import numpy as np

DEEPSEEK_API_KEY = "sk-ebd165927083416b95ae02981d59e56b"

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
    # 改为更新现有记录，避免删除导致会话级联删除
    new_key = secrets.token_urlsafe(32)
    new_expiry = int(time.time()) + 360000

    api_key_obj, created = APIKey.objects.get_or_create(
        user=user.username,
        defaults={
            'key': new_key,
            'expiry_time': new_expiry
        }
    )
    if not created:
        api_key_obj.key = new_key
        api_key_obj.expiry_time = new_expiry
        api_key_obj.save(update_fields=['key', 'expiry_time'])

    logger.info(f"🔑 为用户 {user.username} {'创建' if created else '更新'} API 密钥")
    return new_key

# ==========================
# 会话管理函数
# ==========================
def get_or_create_session(session_id: str, user: APIKey) -> ConversationSession:
    """获取或创建用户的对话会话"""
    session, created = ConversationSession.objects.get_or_create(
        session_id=session_id,
        user=user,
        defaults={'context': ''}
    )
    logger.info(f"[Session Debug] User: {user.user}, session_id: {session_id}, created: {created}, session_pk: {session.pk}")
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

def deepseek_api_call(prompt: str, model: str = "deepseek-chat") -> Optional[str]:
    """
    调用 DeepSeek 官方 API 进行故障分析
    """
    try:
        # 初始化 DeepSeek 客户端
        client = OpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url="https://api.deepseek.com"
        )
        
        # 构建消息
        messages = [
            {
                "role": "system", 
                "content": "你是一个专业的系统运维专家，擅长分析各种故障日志和系统问题。请用中文回答。"
            },
            {
                "role": "user", 
                "content": f"""请分析以下故障日志：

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
        ]
        
        logger.info(f"调用 DeepSeek 模型: {model}")
        
        # 调用 API
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            stream=False,
            temperature=0.3,
            max_tokens=1500
        )
        
        reply = response.choices[0].message.content
        logger.info("✅ DeepSeek API 调用成功")
        return reply
        
    except Exception as e:
        logger.error(f"DeepSeek API 调用失败: {e}")
        return f"❌ DeepSeek API 调用失败: {str(e)}"

# 设置主要的 API 调用函数
deepseek_r1_api_call = deepseek_api_call

logger.info("✅ 服务模块加载完成（APIKey 模型问题已修复）")


# ==========================
# Prompt 工程系统
# ==========================
def create_advanced_prompt_system(log_data: str, log_type: str = "auto") -> dict:
    """
    创建高级分层 Prompt 系统
    """
    
    # 系统角色定义
    system_roles = {
        "senior_sre": """你是顶级站点可靠性工程师(SRE)，拥有15年分布式系统运维经验。
你的专长包括：
- 微服务架构故障诊断
- 云原生环境问题定位
- 性能瓶颈分析
- 容量规划与优化
- 监控体系设计

分析方法论：
1. 使用「根本原因分析(RCA)」方法
2. 应用「5个为什么」追问技术
3. 采用「时间线重构」进行事件复盘
4. 运用「故障树分析(FTA)」系统化排查""",
        
        "performance_analyst": """你是性能优化专家，专注于系统性能分析和调优。
核心能力：
- 代码级性能热点定位
- 系统资源瓶颈识别
- 数据库查询优化
- 网络延迟分析
- 内存泄漏诊断""",
        
        "security_analyst": """你是安全运维专家，专注于安全事件分析和威胁检测。
专业领域：
- 入侵检测与响应
- 恶意行为模式识别
- 漏洞利用分析
- 安全合规审计
- 应急响应处理"""
    }
    
    # 根据日志类型智能选择角色
    role_selector = {
        "error": "senior_sre",
        "performance": "performance_analyst", 
        "security": "security_analyst",
        "database": "performance_analyst",
        "network": "senior_sre"
    }
    
    selected_role = role_selector.get(log_type, "senior_sre")
    
    # 构建精准的用户 Prompt
    user_prompt = f"""
## 日志数据
{log_data}

## 分析要求
请按照以下结构化框架进行深度分析：

### 1. 紧急程度评估
- 故障等级: [P0/P1/P2/P3]
- 业务影响: [描述具体影响]
- 响应时效: [建议响应时间]

### 2. 事件时间线重构

### 3. 根本原因分析（应用5个为什么）
- 表面现象: [第一层现象]
- 为什么发生: [第二层原因] 
- 深层原因: [第三层根本原因]
- 系统性问题: [第四层架构/流程问题]
- 组织层面: [第五层组织/文化因素]

### 4. 影响范围评估
- 直接影响: [服务不可用、数据丢失等]
- 间接影响: [用户体验、业务指标等]
- 潜在风险: [可能引发的连锁反应]

### 5. 解决方案矩阵
| 优先级 | 解决方案 | 实施复杂度 | 预期效果 | 风险控制 |
|--------|----------|------------|----------|----------|
| 紧急修复 | [方案1] | [低/中/高] | [效果描述] | [风险措施] |
| 中期优化 | [方案2] | [低/中/高] | [效果描述] | [风险措施] |
| 长期规划 | [方案3] | [低/中/高] | [效果描述] | [风险措施] |

### 6. 预防措施
- 技术债务清理: [具体任务]
- 监控完善: [新增监控项]
- 流程优化: [改进的运维流程]
- 容灾演练: [建议的演练方案]

请确保分析深度和专业性，提供可立即执行的行动建议。
"""
    
    return {
        "system": system_roles[selected_role],
        "user": user_prompt,
        "role": selected_role
    }

def get_specialized_prompt(log_data: str, log_category: str) -> dict:
    """
    基于日志类型的专业化 Prompt
    """
    
    category_prompts = {
        "java_exception": {
            "system": """你是Java应用专家，精通JVM调优、Spring框架和微服务架构。
特别擅长：
- JVM内存泄漏诊断
- 线程池问题分析  
- 数据库连接池优化
- 框架级异常解读""",
            "user": f"""
Java异常日志分析：

{log_data}

请重点分析：
1. 异常链解读：识别根本异常 vs 包装异常
2. 堆栈跟踪分析：定位问题代码位置和调用链路
3. JVM状态评估：内存、GC、线程状态
4. 框架上下文：Spring、Tomcat等框架相关线索
5. 依赖服务影响：数据库、缓存、消息队列等

提供具体的代码修复建议和参数调优方案。
"""
        },
        
        "database_slow_query": {
            "system": """你是数据库性能专家，精通SQL优化、索引设计和数据库架构。
专业领域：
- 执行计划分析
- 索引优化策略
- 锁竞争解决
- 查询重写优化""",
            "user": f"""
数据库慢查询分析：

{log_data}

请深度分析：
1. 查询执行计划解读
2. 索引使用情况评估
3. 表扫描 vs 索引扫描成本
4. 锁等待和阻塞分析
5. 数据库参数调优建议

提供具体的SQL优化方案和索引创建语句。
"""
        }
    }
    
    return category_prompts.get(log_category, category_prompts["java_exception"])

def classify_log_type(log_data: str) -> str:
    """
    智能识别日志类型，选择最合适的分析策略
    """
    if not log_data:
        return "general_error"
        
    log_lower = log_data.lower()
    
    # 关键词匹配分类
    if any(keyword in log_lower for keyword in ['exception', 'error', 'stacktrace', 'nullpointer']):
        return "java_exception"
    elif any(keyword in log_lower for keyword in ['slow query', 'select', 'update', 'insert', 'database']):
        return "database_slow_query" 
    elif any(keyword in log_lower for keyword in ['pod', 'container', 'k8s', 'kubernetes', 'crashloop']):
        return "kubernetes_pod_crash"
    elif any(keyword in log_lower for keyword in ['timeout', 'connection', 'network', 'dns', 'socket']):
        return "network_connectivity"
    elif any(keyword in log_lower for keyword in ['memory', 'gc', 'heap', 'outofmemory']):
        return "memory_issue"
    elif any(keyword in log_lower for keyword in ['security', 'firewall', 'authentication', 'authorization']):
        return "security_incident"
    else:
        return "general_error"

def is_high_quality_analysis(analysis_text: str) -> bool:
    """
    评估分析质量
    """
    if not analysis_text:
        return False
        
    quality_indicators = [
        "根本原因",
        "时间线",
        "解决方案",
        "优先级",
        "预防措施"
    ]
    
    score = sum(1 for indicator in quality_indicators if indicator in analysis_text)
    return score >= 3

def enhance_analysis_output(analysis: str, log_type: str) -> str:
    """
    增强分析输出格式
    """
    enhancement = f"""
# 🎯 智能故障分析报告
**分析类型**: {log_type.upper()}  
**分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**置信度**: ⭐⭐⭐⭐☆

{analysis}

---
*本分析由AI运维专家系统生成，建议结合实际情况验证后执行*
"""
    return enhancement  

def ollama_direct_call_with_messages(messages: list, model: str = "qwen2.5:7b") -> str:
    """
    支持消息列表的Ollama调用 - 用于高级Prompt系统
    """
    try:
        url = "http://localhost:11434/api/chat"
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "top_p": 0.9,
                "max_tokens": 4000
            }
        }
        
        logger.info(f"调用 Ollama 模型进行高级分析: {model}")
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()
        
        result = response.json()
        reply = result.get('message', {}).get('content', '')
        logger.info("✅ Ollama 高级分析调用成功")
        return reply
        
    except requests.exceptions.ConnectionError:
        logger.error("无法连接到 Ollama 服务")
        raise Exception("无法连接到本地模型服务")
    except requests.exceptions.Timeout:
        logger.error("Ollama 请求超时")
        raise Exception("模型响应超时")
    except Exception as e:
        logger.error(f"Ollama API 调用失败: {e}")
        raise

def deepseek_api_call_with_messages(messages: list, model: str = "deepseek-chat") -> str:
    """
    支持消息列表的DeepSeek调用 - 用于高级Prompt系统
    """
    try:
        client = OpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url="https://api.deepseek.com"
        )
        
        logger.info(f"调用 DeepSeek 模型进行高级分析: {model}")
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            stream=False,
            temperature=0.1,
            max_tokens=4000
        )
        
        reply = response.choices[0].message.content
        logger.info("✅ DeepSeek 高级分析调用成功")
        return reply
        
    except Exception as e:
        logger.error(f"DeepSeek API 调用失败: {e}")
        raise

# def advanced_ai_analysis(log_data: str, use_ollama: bool = False) -> str:
#     """
#     高级AI分析 - 集成智能分类和专业化Prompt
#     """
#     try:
#         # 1. 智能分类日志类型
#         log_type = classify_log_type(log_data)
#         logger.info(f"识别到日志类型: {log_type}")
        
#         # 2. 获取专业化Prompt
#         if log_type == "general_error":
#             prompt_data = create_advanced_prompt_system(log_data)
#         else:
#             prompt_data = get_specialized_prompt(log_data, log_type)
        
#         # 3. 构建消息
#         messages = [
#             {"role": "system", "content": prompt_data["system"]},
#             {"role": "user", "content": prompt_data["user"]}
#         ]
        
#         # 4. 调用AI服务
#         if use_ollama:
#             result = ollama_direct_call_with_messages(messages)
#         else:
#             result = deepseek_api_call_with_messages(messages)
        
#         # 5. 后处理和分析质量检查
#         if is_high_quality_analysis(result):
#             return enhance_analysis_output(result, log_type)
#         else:
#             # 如果质量不高，回退到基础分析
#             logger.warning("分析质量不高，使用基础分析")
#             return f"分析完成，但深度有限。建议提供更详细的日志信息。\n\n{result}"
            
#     except Exception as e:
#         logger.error(f"高级分析失败: {e}")
#         # 回退到基础分析
#         return f"❌ 高级分析失败，错误: {str(e)}"

RAG_AVAILABLE = False
rag_orchestrator = None

try:
    from deepseek_api.rag_system.core.config import RAGConfig
    from deepseek_api.rag_system.core.orchestrator import RAGOrchestrator
    
    # 初始化RAG系统
    rag_config = RAGConfig()
    rag_orchestrator = RAGOrchestrator(rag_config)
    RAG_AVAILABLE = True
    
    logger.info("""
    ✅ RAG系统集成成功
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    📊 系统统计
    {}
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    """.format(rag_orchestrator.get_system_stats()))
    
except ImportError as e:
    logger.warning(f"⚠️ RAG系统导入失败: {e}")
    logger.warning("💡 提示: 请确保 rag_system 目录结构正确")
except Exception as e:
    logger.error(f"❌ RAG系统初始化失败: {e}", exc_info=True)

# ==========================
# 改进的高级分析函数
# ==========================
def advanced_ai_analysis(log_data: str, use_ollama: bool = False) -> str:
    """
    改进的AI分析 - 集成RAG系统
    
    改进点:
    1. 优先使用RAG检索相关知识
    2. 构建增强的Prompt
    3. 使用思维链推理
    4. 结果质量验证
    """
    try:
        logger.info("🚀 启动高级分析系统")
        
        # 步骤1: 使用RAG检索相关知识
        rag_result = None
        if RAG_AVAILABLE and rag_orchestrator:
            logger.info("📚 使用RAG系统检索知识...")
            rag_result = rag_orchestrator.analyze_query(log_data)
            
            if rag_result['success']:
                logger.info(f"✅ RAG检索成功: 找到 {rag_result['retrieved_count']} 条相关知识")
            else:
                logger.warning("⚠️ RAG检索未找到相关知识,使用基础分析")
        
        # 步骤2: 构建Prompt
        if rag_result and rag_result['success']:
            # 使用RAG增强的Prompt
            prompt = rag_result['enhanced_prompt']
        else:
            # 使用基础Prompt
            prompt = _build_basic_prompt(log_data)
        
        # 步骤3: 调用大模型
        messages = [
            {
                "role": "system",
                "content": "你是一位经验丰富的SRE专家,擅长分析各类系统故障。请基于提供的专业知识进行深度分析。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        # 选择模型
        if use_ollama:
            result = ollama_direct_call_with_messages(messages)
        else:
            result = deepseek_api_call_with_messages(messages)
        
        # 步骤4: 结果增强
        enhanced_result = _enhance_analysis_output(
            result,
            rag_result if rag_result else None
        )
        
        logger.info("✅ 高级分析完成")
        return enhanced_result
        
    except Exception as e:
        logger.error(f"❌ 高级分析失败: {e}", exc_info=True)
        return f"❌ 分析失败: {str(e)}\n\n请检查日志格式或联系技术支持。"

def _build_basic_prompt(log_data: str) -> str:
    """构建基础Prompt(RAG不可用时使用)"""
    return f"""请分析以下故障日志:

```
{log_data}
```

请按以下格式输出:

## 故障概要
[简要描述]

## 严重程度
[P0/P1/P2/P3]

## 根因分析
[深入分析原因]

## 解决方案
[具体操作步骤]

## 预防措施
[长期改进建议]
"""

def _enhance_analysis_output(analysis: str, rag_result: Dict = None) -> str:
    """增强分析输出"""
    from datetime import datetime
    
    header = f"""# 🤖 AI故障分析报告
**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**分析引擎**: DeepSeek AI + RAG增强
"""
    
    if rag_result and rag_result.get('success'):
        stats = rag_result.get('statistics', {})
        header += f"""**知识检索**: 成功检索 {rag_result['retrieved_count']} 条专业知识
**平均相关度**: {stats.get('avg_score', 0):.2f}

"""
    else:
        header += "**知识检索**: 基础分析模式\n\n"
    
    footer = """
---
*本分析由AI生成,建议结合实际情况验证*
"""
    
    return header + "---\n\n" + analysis + footer

def ollama_direct_call_with_messages(messages: list, model: str = "qwen2.5:7b") -> str:
    """Ollama API调用"""
    try:
        import requests
        url = "http://localhost:11434/api/chat"
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "max_tokens": 4000
            }
        }
        
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()
        return response.json().get('message', {}).get('content', '')
        
    except Exception as e:
        logger.error(f"Ollama调用失败: {e}")
        raise

def deepseek_api_call_with_messages(messages: list, model: str = "deepseek-chat") -> str:
    """DeepSeek API调用"""
    try:
        from openai import OpenAI
        client = OpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url="https://api.deepseek.com"
        )
        
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.1,
            max_tokens=4000
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        logger.error(f"DeepSeek调用失败: {e}")
        raise
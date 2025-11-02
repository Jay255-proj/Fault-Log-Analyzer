"""
不初始化 RAG 的服务模块 - 直接使用 Ollama 进行分析
"""
import logging
import requests
from typing import Optional
import os

logger = logging.getLogger(__name__)

# 全局变量，避免重复初始化
_rag_initialized = False

def ollama_direct_call(prompt: str, model: str = "deepseek-r1:7b") -> Optional[str]:
    """
    直接调用 Ollama 进行故障分析，不进行 RAG 检索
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
        
        logger.info(f"直接调用 Ollama 模型: {model}")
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

# 替换原来的函数
deepseek_r1_api_call = ollama_direct_call

# 保留其他必要函数
from deepseek_api.services import (
    get_or_create_session, 
    get_cached_reply, 
    set_cached_reply,
    generate_cache_key
)

# 设置 RAG 已初始化，避免重复初始化
_rag_initialized = True
logger.info("✅ 服务模块已加载（RAG 初始化已跳过）")

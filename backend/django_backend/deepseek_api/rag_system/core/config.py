"""
RAG系统配置
"""
import os
from dataclasses import dataclass, field
from typing import Dict, Any

@dataclass
class RAGConfig:
    """RAG系统配置"""
    
    # 向量检索配置
    embedding_dimension: int = 384
    top_k: int = 5
    similarity_threshold: float = 0.5  # 降低阈值,增加召回
    
    # 混合检索权重配置
    keyword_exact_weight: float = 2.0  # 精确关键词匹配权重
    keyword_partial_weight: float = 1.5  # 部分匹配权重
    category_weight: float = 1.5  # 类别匹配权重
    severity_weight: float = 1.0  # 严重程度权重
    
    # 模型配置
    llm_model: str = "deepseek-chat"
    llm_temperature: float = 0.1  # 降低温度提高稳定性
    llm_max_tokens: int = 4000
    
    # Prompt策略
    use_cot: bool = True  # 是否使用思维链
    use_few_shot: bool = True  # 是否使用Few-shot
    
    # 知识库配置
    knowledge_sources: Dict[str, str] = field(default_factory=lambda: {
        "java": "Java异常与JVM调优",
        "database": "数据库性能优化",
        "network": "网络故障诊断",
        "system": "系统性能分析",
        "kubernetes": "K8s容器编排"
    })
    
    # 日志分类关键词
    log_patterns: Dict[str, list] = field(default_factory=lambda: {
        "java": [
            "exception", "error", "stacktrace", "nullpointer",
            "outofmemory", "stackoverflow", "classnotfound"
        ],
        "database": [
            "slow query", "deadlock", "lock wait", "timeout",
            "connection", "mysql", "postgresql", "sql"
        ],
        "kubernetes": [
            "pod", "container", "crashloop", "imagepull",
            "k8s", "kubernetes", "deployment"
        ],
        "network": [
            "timeout", "connection refused", "dns", "socket",
            "network", "tcp", "http"
        ],
        "system": [
            "cpu", "memory", "disk", "load", "io",
            "process", "thread"
        ]
    })
    
    # 严重程度关键词
    severity_keywords: Dict[str, list] = field(default_factory=lambda: {
        "critical": ["critical", "fatal", "crash", "down", "outage"],
        "high": ["error", "exception", "failed", "timeout"],
        "medium": ["warning", "slow", "degraded"],
        "low": ["info", "debug", "notice"]
    })
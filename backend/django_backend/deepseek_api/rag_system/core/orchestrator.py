"""
RAG编排器
"""
import logging
from typing import Dict, Any, List
from ..knowledge.expert_knowledge import ExpertKnowledgeBase
from ..knowledge.vector_store import AdvancedVectorStore
from ..retrieval.hybrid_retriever import HybridRetriever
from .config import RAGConfig

logger = logging.getLogger(__name__)

class RAGOrchestrator:
    """RAG系统编排器"""
    
    def __init__(self, config: RAGConfig = None):
        self.config = config or RAGConfig()
        self._initialize_components()
    
    def _initialize_components(self):
        """初始化RAG组件"""
        logger.info("🔄 正在初始化RAG系统...")
        
        try:
            # 1. 初始化知识库
            logger.info("📚 加载专家知识库...")
            self.knowledge_base = ExpertKnowledgeBase(self.config)
            
            # 2. 初始化向量存储
            logger.info("🗄️ 初始化向量存储...")
            self.vector_store = AdvancedVectorStore(self.config)
            
            # 3. 加载知识到向量存储
            all_knowledge = self.knowledge_base.get_all_knowledge()
            self.vector_store.add_documents(all_knowledge)
            
            # 4. 初始化混合检索器
            logger.info("🔍 初始化混合检索器...")
            self.retriever = HybridRetriever(
                self.vector_store,
                self.knowledge_base,
                self.config
            )
            
            # 5. 输出统计信息
            stats = self.vector_store.get_statistics()
            logger.info(f"""
✅ RAG系统初始化完成
   📊 总知识数: {stats['total_documents']}
   📁 类别分布: {stats['categories']}
   ⚠️ 严重程度: {stats['severities']}
   📖 词汇量: {stats['vocab_size']}
            """)
            
        except Exception as e:
            logger.error(f"❌ RAG系统初始化失败: {e}", exc_info=True)
            raise
    
    def analyze_query(self, query: str, filters: Dict[str, Any] = None) -> Dict[str, Any]:
        """分析查询并返回增强的上下文"""
        try:
            logger.info(f"🔍 RAG分析查询: {query[:100]}...")
            
            # 1. 检索相关知识
            retrieved_docs = self.retriever.retrieve(query, filters)
            
            if not retrieved_docs:
                logger.warning("⚠️ 未检索到相关知识")
                return {
                    "success": False,
                    "response": "未找到相关专业知识,将使用基础分析",
                    "retrieved_count": 0,
                    "retrieved_docs": [],
                    "context": ""
                }
            
            # 2. 构建增强上下文
            context = self._build_rich_context(retrieved_docs)
            
            # 3. 构建增强Prompt
            enhanced_prompt = self._build_enhanced_prompt(query, retrieved_docs)
            
            # 4. 返回结果
            return {
                "success": True,
                "context": context,
                "enhanced_prompt": enhanced_prompt,
                "retrieved_count": len(retrieved_docs),
                "retrieved_docs": retrieved_docs[:3],  # 只返回前3条用于展示
                "statistics": self._get_retrieval_stats(retrieved_docs)
            }
            
        except Exception as e:
            logger.error(f"❌ RAG分析失败: {e}", exc_info=True)
            return {
                "success": False,
                "response": f"RAG分析失败: {str(e)}",
                "retrieved_count": 0,
                "retrieved_docs": [],
                "context": ""
            }
    
    def _build_rich_context(self, retrieved_docs: List[Dict[str, Any]]) -> str:
        """构建丰富的上下文信息"""
        context_parts = ["## 📚 相关专业知识\n"]
        
        for i, doc_info in enumerate(retrieved_docs[:3], 1):
            doc = doc_info['document']
            score = doc_info['final_score']
            metadata = doc.get('metadata', {})
            
            # 格式化知识条目
            entry = f"""
### [{i}] {metadata.get('topic', '知识条目').upper()} 
**类别**: {metadata.get('category', 'N/A')} | **严重程度**: {metadata.get('severity', 'N/A')} | **相关度**: {score:.2f}

{doc['content']}
"""
            context_parts.append(entry)
            
            # 添加匹配信息
            if 'match_info' in doc_info:
                match_info = doc_info['match_info']
                if 'keywords' in match_info:
                    context_parts.append(f"*匹配关键词: {', '.join(match_info['keywords'])}*\n")
        
        return '\n'.join(context_parts)
    
    def _build_enhanced_prompt(self, query: str, retrieved_docs: List[Dict[str, Any]]) -> str:
        """构建增强的Prompt"""
        context = self._build_rich_context(retrieved_docs)
        
        prompt = f"""{context}

---

## 🎯 分析任务
请基于以上专业知识,深度分析以下故障日志:

```
{query}
```

## 📋 分析要求
1. **准确性**: 基于提供的专业知识进行分析,不要臆测
2. **深度**: 使用5-Why方法挖掘根本原因
3. **可操作性**: 提供具体的、可立即执行的解决方案
4. **完整性**: 包含故障描述、根因、解决方案、预防措施

## 📊 输出格式

### 🎯 故障概要
[1-2句话概括核心问题]

### ⚠️ 严重程度评估
- **级别**: [P0紧急/P1高/P2中/P3低]
- **影响范围**: [具体描述]
- **处理时效**: [立即/24小时/本周]

### 🔍 根因分析
**现象**: [直接观察到的问题]
**原因链**:
1. [表层原因]
2. [中层原因]
3. [根本原因]

### 💡 解决方案

#### 立即处理(0-2小时)
```bash
# 具体命令或操作步骤
```
**预期效果**: [说明预期结果]
**风险提示**: [潜在风险]

#### 短期优化(本周)
- [优化建议1]
- [优化建议2]

#### 长期改进(本月)
- [架构/流程改进]

### 🛡️ 预防措施
- **监控**: [需要配置的监控指标]
- **告警**: [告警规则建议]
- **文档**: [需要更新的文档]

注意: 所有建议必须具体、可执行,避免泛泛而谈。"""
        
        return prompt
    
    def _get_retrieval_stats(self, retrieved_docs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """获取检索统计信息"""
        if not retrieved_docs:
            return {}
        
        categories = {}
        severities = {}
        avg_score = 0
        
        for doc_info in retrieved_docs:
            metadata = doc_info['document'].get('metadata', {})
            cat = metadata.get('category', 'unknown')
            sev = metadata.get('severity', 'unknown')
            
            categories[cat] = categories.get(cat, 0) + 1
            severities[sev] = severities.get(sev, 0) + 1
            avg_score += doc_info['final_score']
        
        return {
            "categories": categories,
            "severities": severities,
            "avg_score": avg_score / len(retrieved_docs),
            "max_score": max(d['final_score'] for d in retrieved_docs),
            "min_score": min(d['final_score'] for d in retrieved_docs)
        }
    
    def get_system_stats(self) -> Dict[str, Any]:
        """获取系统统计信息"""
        return {
            "config": {
                "top_k": self.config.top_k,
                "similarity_threshold": self.config.similarity_threshold,
                "llm_model": self.config.llm_model
            },
            "knowledge_base": self.vector_store.get_statistics()
        }
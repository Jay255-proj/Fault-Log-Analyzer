"""
混合检索器
"""
import logging
import re
from typing import List, Dict, Any, Set
import numpy as np

logger = logging.getLogger(__name__)

class HybridRetriever:
    """混合检索器 - 结合语义、关键词、类别多种策略"""
    
    def __init__(self, vector_store, knowledge_base, config):
        self.vector_store = vector_store
        self.knowledge_base = knowledge_base
        self.config = config
    
    def retrieve(self, query: str, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """混合检索主函数"""
        logger.info(f"🔍 开始混合检索: {query[:100]}...")
        
        # 策略1: 语义检索(TF-IDF向量相似度)
        semantic_results = self._semantic_retrieval(query)
        logger.info(f"📊 语义检索结果: {len(semantic_results)} 条")
        
        # 策略2: 精确关键词匹配
        exact_keyword_results = self._exact_keyword_retrieval(query)
        logger.info(f"🎯 精确关键词匹配: {len(exact_keyword_results)} 条")
        
        # 策略3: 部分关键词匹配
        partial_keyword_results = self._partial_keyword_retrieval(query)
        logger.info(f"🔎 部分关键词匹配: {len(partial_keyword_results)} 条")
        
        # 策略4: 类别匹配
        category_results = self._category_retrieval(query)
        logger.info(f"📁 类别匹配: {len(category_results)} 条")
        
        # 策略5: 严重程度匹配
        severity_results = self._severity_retrieval(query)
        logger.info(f"⚠️ 严重程度匹配: {len(severity_results)} 条")
        
        # 结果融合
        fused_results = self._fuse_all_results(
            semantic_results,
            exact_keyword_results,
            partial_keyword_results,
            category_results,
            severity_results
        )
        
        # 应用过滤器
        if filters:
            fused_results = [r for r in fused_results if self._apply_filters(r['document'], filters)]
        
        # 应用相似度阈值
        filtered_results = [
            r for r in fused_results
            if r['final_score'] >= self.config.similarity_threshold
        ]
        
        logger.info(f"✅ 混合检索完成: 返回 {len(filtered_results[:self.config.top_k])} 条高质量结果")
        return filtered_results[:self.config.top_k]
    
    def _semantic_retrieval(self, query: str) -> List[Dict[str, Any]]:
        """语义检索"""
        query_embedding = self.vector_store.embeddings.embed_query(query)
        return self.vector_store.search(query_embedding, self.config.top_k * 3)
    
    def _exact_keyword_retrieval(self, query: str) -> List[Dict[str, Any]]:
        """精确关键词匹配"""
        keywords = self._extract_tech_keywords(query)
        if not keywords:
            return []
        
        results = []
        for doc in self.vector_store.get_all_documents():
            content_lower = doc['content'].lower()
            metadata_keywords = doc['metadata'].get('keywords', [])
            
            # 检查查询关键词是否在文档内容或元数据中
            matched_keywords = [
                kw for kw in keywords
                if kw in content_lower or kw in metadata_keywords
            ]
            
            if matched_keywords:
                # 精确匹配得分
                score = len(matched_keywords) / len(keywords)
                results.append({
                    'document': doc,
                    'score': score,
                    'matched_keywords': matched_keywords,
                    'type': 'exact_keyword'
                })
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results
    
    def _partial_keyword_retrieval(self, query: str) -> List[Dict[str, Any]]:
        """部分关键词匹配(模糊匹配)"""
        query_words = set(self._tokenize(query))
        
        results = []
        for doc in self.vector_store.get_all_documents():
            content_words = set(self._tokenize(doc['content']))
            common_words = query_words.intersection(content_words)
            
            if common_words:
                score = len(common_words) / len(query_words)
                results.append({
                    'document': doc,
                    'score': score,
                    'type': 'partial_keyword'
                })
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results
    
    def _category_retrieval(self, query: str) -> List[Dict[str, Any]]:
        """基于类别的检索"""
        # 识别查询的类别
        query_category = self._classify_query(query)
        if not query_category:
            return []
        
        results = []
        for doc in self.vector_store.get_all_documents():
            if doc['metadata'].get('category') == query_category:
                results.append({
                    'document': doc,
                    'score': 1.0,
                    'type': 'category',
                    'matched_category': query_category
                })
        
        return results
    
    def _severity_retrieval(self, query: str) -> List[Dict[str, Any]]:
        """基于严重程度的检索"""
        query_severity = self._detect_severity(query)
        if not query_severity:
            return []
        
        results = []
        for doc in self.vector_store.get_all_documents():
            doc_severity = doc['metadata'].get('severity')
            if doc_severity == query_severity:
                results.append({
                    'document': doc,
                    'score': 1.0,
                    'type': 'severity',
                    'matched_severity': query_severity
                })
        
        return results
    
    def _fuse_all_results(self, *result_lists) -> List[Dict[str, Any]]:
        """融合多个检索结果"""
        fused = {}
        
        # 定义权重
        weights = {
            'semantic': 1.0,
            'exact_keyword': self.config.keyword_exact_weight,
            'partial_keyword': self.config.keyword_partial_weight,
            'category': self.config.category_weight,
            'severity': self.config.severity_weight
        }
        
        # 合并所有结果
        all_results = []
        for idx, results in enumerate(result_lists):
            result_type = ['semantic', 'exact_keyword', 'partial_keyword', 'category', 'severity'][idx]
            for result in results:
                result['result_type'] = result_type
                all_results.append(result)
        
        # 按文档ID融合得分
        for result in all_results:
            doc_id = id(result['document'])
            result_type = result.get('result_type', 'semantic')
            weight = weights.get(result_type, 1.0)
            weighted_score = result['score'] * weight
            
            if doc_id not in fused:
                fused[doc_id] = {
                    'document': result['document'],
                    'final_score': weighted_score,
                    'score_details': {result_type: result['score']},
                    'match_info': {}
                }
                # 保存匹配信息
                if 'matched_keywords' in result:
                    fused[doc_id]['match_info']['keywords'] = result['matched_keywords']
                if 'matched_category' in result:
                    fused[doc_id]['match_info']['category'] = result['matched_category']
            else:
                # 累加得分
                fused[doc_id]['final_score'] += weighted_score
                fused[doc_id]['score_details'][result_type] = result['score']
        
        # 归一化最终得分(除以应用的策略数量)
        for doc_id in fused:
            num_strategies = len(fused[doc_id]['score_details'])
            fused[doc_id]['final_score'] /= num_strategies
        
        # 排序
        return sorted(fused.values(), key=lambda x: x['final_score'], reverse=True)
    
    def _extract_tech_keywords(self, text: str) -> List[str]:
        """提取技术关键词"""
        tech_keywords_set = {
            # Java相关
            'exception', 'error', 'nullpointer', 'outofmemory', 'stackoverflow',
            'classnotfound', 'threadpool', 'deadlock', 'gc', 'jvm', 'heap',
            # 数据库相关
            'mysql', 'sql', 'query', 'slow', 'deadlock', 'lock', 'index',
            'connection', 'pool', 'timeout', 'database',
            # 网络相关
            'timeout', 'connection', 'refused', 'network', 'dns', 'tcp',
            'socket', 'http', 'ping',
            # 系统相关
            'cpu', 'memory', 'disk', 'io', 'load', 'process', 'thread',
            # K8s相关
            'pod', 'container', 'kubernetes', 'k8s', 'crashloop', 'imagepull',
            'deployment', 'service', 'node'
        }
        
        words = self._tokenize(text)
        return [w for w in words if w in tech_keywords_set]
    
    def _tokenize(self, text: str) -> List[str]:
        """分词"""
        text = text.lower()
        text = re.sub(r'[^\w\s\u4e00-\u9fff]', ' ', text)
        words = text.split()
        return [w for w in words if len(w) > 1]
    
    def _classify_query(self, query: str) -> str:
        """分类查询"""
        query_lower = query.lower()
        
        for category, patterns in self.config.log_patterns.items():
            if any(pattern in query_lower for pattern in patterns):
                return category
        
        return None
    
    def _detect_severity(self, query: str) -> str:
        """检测严重程度"""
        query_lower = query.lower()
        
        for severity, keywords in self.config.severity_keywords.items():
            if any(kw in query_lower for kw in keywords):
                return severity
        
        return None
    
    def _apply_filters(self, doc: Dict[str, Any], filters: Dict[str, Any]) -> bool:
        """应用过滤器"""
        for key, value in filters.items():
            if doc['metadata'].get(key) != value:
                return False
        return True
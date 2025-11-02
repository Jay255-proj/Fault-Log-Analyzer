"""
向量存储
"""
import numpy as np
import logging
from typing import List, Dict, Any
from collections import Counter
import re

logger = logging.getLogger(__name__)

class ImprovedEmbeddings:
    """改进的嵌入模型 - 基于TF-IDF"""
    
    def __init__(self, dimension=384):
        self.dimension = dimension
        self.vocab = {}
        self.idf = {}
        self.is_fitted = False
    
    def fit(self, documents: List[str]):
        """训练TF-IDF模型"""
        logger.info("🔧 开始训练TF-IDF模型...")
        
        # 分词并统计
        all_words = []
        doc_word_sets = []
        
        for doc in documents:
            words = self._tokenize(doc)
            all_words.extend(words)
            doc_word_sets.append(set(words))
        
        # 构建词汇表(取最常见的词)
        word_counts = Counter(all_words)
        self.vocab = {
            word: idx 
            for idx, (word, _) in enumerate(word_counts.most_common(self.dimension))
        }
        
        # 计算IDF
        num_docs = len(documents)
        for word in self.vocab:
            doc_count = sum(1 for doc_words in doc_word_sets if word in doc_words)
            self.idf[word] = np.log((num_docs + 1) / (doc_count + 1)) + 1
        
        self.is_fitted = True
        logger.info(f"✅ TF-IDF模型训练完成: 词汇量={len(self.vocab)}")
    
    def _tokenize(self, text: str) -> List[str]:
        """分词"""
        # 转小写
        text = text.lower()
        # 移除特殊字符,保留中文、英文、数字
        text = re.sub(r'[^\w\s\u4e00-\u9fff]', ' ', text)
        # 分词
        words = text.split()
        # 过滤停用词和短词
        stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with'}
        words = [w for w in words if len(w) > 1 and w not in stopwords]
        return words
    
    def embed_query(self, text: str) -> np.ndarray:
        """生成TF-IDF向量"""
        if not self.is_fitted:
            logger.warning("⚠️ 模型未训练,返回零向量")
            return np.zeros(self.dimension)
        
        vector = np.zeros(self.dimension)
        words = self._tokenize(text)
        
        if not words:
            return vector
        
        # 统计词频
        word_counts = Counter(words)
        
        # 计算TF-IDF
        for word, count in word_counts.items():
            if word in self.vocab:
                idx = self.vocab[word]
                tf = count / len(words)
                idf = self.idf.get(word, 1.0)
                vector[idx] = tf * idf
        
        # L2归一化
        norm = np.linalg.norm(vector)
        return vector / norm if norm > 0 else vector
    
    def embed_documents(self, documents: List[str]) -> List[np.ndarray]:
        """批量生成向量"""
        return [self.embed_query(doc) for doc in documents]

class AdvancedVectorStore:
    """高级向量存储"""
    
    def __init__(self, config):
        self.config = config
        self.embeddings = ImprovedEmbeddings(dimension=config.embedding_dimension)
        self.documents = []
        self.vectors = []
    
    def add_documents(self, documents: List[Dict[str, Any]]):
        """添加文档到向量存储"""
        if not documents:
            logger.warning("⚠️ 没有文档需要添加")
            return
        
        logger.info(f"📥 添加文档到向量存储: {len(documents)} 个")
        
        # 提取文本内容用于训练
        texts = [doc['content'] for doc in documents]
        
        # 训练TF-IDF模型
        self.embeddings.fit(texts)
        
        # 生成向量
        for doc in documents:
            embedding = self.embeddings.embed_query(doc['content'])
            doc['embedding'] = embedding
            doc['embedding_norm'] = np.linalg.norm(embedding)
        
        self.documents.extend(documents)
        logger.info(f"✅ 向量存储完成: 共 {len(self.documents)} 个文档")
    
    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[Dict[str, Any]]:
        """语义搜索"""
        if not self.documents:
            logger.warning("⚠️ 向量存储为空")
            return []
        
        results = []
        query_norm = np.linalg.norm(query_embedding)
        
        if query_norm == 0:
            logger.warning("⚠️ 查询向量为零向量")
            return []
        
        for doc in self.documents:
            # 计算余弦相似度
            similarity = np.dot(query_embedding, doc['embedding']) / (query_norm * doc['embedding_norm'] + 1e-10)
            results.append({
                'document': doc,
                'score': float(similarity)
            })
        
        # 排序并返回top_k
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:top_k]
    
    def get_all_documents(self) -> List[Dict[str, Any]]:
        """获取所有文档"""
        return self.documents
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        categories = {}
        severities = {}
        
        for doc in self.documents:
            cat = doc['metadata'].get('category', 'unknown')
            sev = doc['metadata'].get('severity', 'unknown')
            categories[cat] = categories.get(cat, 0) + 1
            severities[sev] = severities.get(sev, 0) + 1
        
        return {
            "total_documents": len(self.documents),
            "categories": categories,
            "severities": severities,
            "vocab_size": len(self.embeddings.vocab) if self.embeddings.is_fitted else 0
        }
import os
import json
import logging
import pandas as pd
import threading
from typing import Any, Dict, List, Optional

# 关闭 Chroma 遥测
os.environ["ANONYMIZED_TELEMETRY"] = "false"
os.environ["DISABLE_TELEMETRY"] = "1"
os.environ["CHROMA_TELEMETRY_ENABLED"] = "false"

# ==========================
# 模型与嵌入模块
# ==========================
from langchain_community.llms import Ollama
from langchain_community.embeddings import OllamaEmbeddings
from llama_index.llms.langchain import LangChainLLM

# ==========================
# llama-index + chroma
# ==========================
import chromadb
from llama_index.core import Settings, Document, VectorStoreIndex, StorageContext
from llama_index.vector_stores.chroma import ChromaVectorStore

# ==========================
# LangChain 提示模板
# ==========================
from langchain.prompts import ChatPromptTemplate, HumanMessagePromptTemplate, SystemMessagePromptTemplate

# ==========================
# 全局日志配置
# ==========================
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# ==========================
# 单例锁
# ==========================
_instance_lock = threading.Lock()
_system_instance = None

class TopKLogSystem:
    def __init__(self, log_path: str, llm: str, embedding_model: str) -> None:
        """初始化日志分析系统 - 延迟初始化模式"""
        self.log_path = log_path
        self.embedding_model_name = embedding_model
        self.llm_model_name = llm
        self._initialized = False
        self.embedding_model = None
        self.llm = None
        self.log_index = None
        
        logger.info(f"✅ TopKLogSystem 创建（延迟初始化模式）")

    def _ensure_initialized(self):
        """确保系统已初始化"""
        if not self._initialized:
            logger.info("🔄 开始初始化 RAG 系统...")
            try:
                # 初始化模型
                self.embedding_model = OllamaEmbeddings(model=self.embedding_model_name)
                self.llm = Ollama(model=self.llm_model_name, temperature=0.1)
                
                # 包装为 LlamaIndex 可识别的 LLM
                wrapped_llm = LangChainLLM(llm=self.llm)
                Settings.llm = wrapped_llm
                Settings.embed_model = self.embedding_model

                # 构建向量数据库
                self._build_vectorstore()
                self._initialized = True
                logger.info(f"✅ RAG 系统初始化完成")
            except Exception as e:
                logger.error(f"❌ RAG 系统初始化失败: {e}")
                # 即使失败也标记为已初始化，避免重复尝试
                self._initialized = True

    def _build_vectorstore(self):
        """构建向量数据库"""
        vector_store_path = "./data/vector_stores"
        os.makedirs(vector_store_path, exist_ok=True)

        chroma_client = chromadb.PersistentClient(path=vector_store_path)
        log_collection = chroma_client.get_or_create_collection("log_collection")
        log_vector_store = ChromaVectorStore(chroma_collection=log_collection)
        log_storage_context = StorageContext.from_defaults(vector_store=log_vector_store)

        log_documents = self._load_documents(self.log_path)
        if not log_documents:
            logger.warning("⚠️ 未检测到任何日志文件，系统将在空索引模式下运行")
            return

        try:
            self.log_index = VectorStoreIndex.from_documents(
                log_documents,
                storage_context=log_storage_context,
                show_progress=True,
            )
            logger.info(f"📚 日志索引构建完成，共 {len(log_documents)} 条日志文档")
        except Exception as e:
            logger.error(f"❌ 构建日志索引失败: {e}")

    @staticmethod
    def _load_documents(data_path: str) -> List[Document]:
        """加载日志文件"""
        if not os.path.exists(data_path):
            logger.warning(f"数据路径不存在: {data_path}")
            return []

        documents = []
        for file in os.listdir(data_path):
            ext = os.path.splitext(file)[1]
            if ext not in [".txt", ".md", ".json", ".jsonl", ".csv"]:
                continue

            file_path = os.path.join(data_path, file)
            try:
                if ext == ".csv":
                    for chunk in pd.read_csv(file_path, chunksize=1000):
                        for row in chunk.itertuples(index=False):
                            documents.append(Document(text=str(row)))
                else:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if len(content) > 8000:
                            content = content[:8000] + "\n...（内容过长已截断）"
                        documents.append(Document(text=content))
            except Exception as e:
                logger.error(f"加载文档失败 {file_path}: {e}")
        return documents

    def retrieve_logs(self, query: str, top_k: int = 10) -> List[Dict]:
        """检索相关日志"""
        self._ensure_initialized()
        if not self.log_index:
            return []

        try:
            retriever = self.log_index.as_retriever(similarity_top_k=top_k)
            results = retriever.retrieve(query)
            formatted = [{"content": r.text, "score": round(r.score, 4)} for r in results]
            logger.info(f"🔍 从日志库中检索出 {len(formatted)} 条相关记录")
            return formatted
        except Exception as e:
            logger.error(f"日志检索失败: {e}")
            return []

    def _build_prompt(self, query: str, context: List[Dict]) -> List[Dict]:
        """构建提示词"""
        system_message = SystemMessagePromptTemplate.from_template(
            "你是一名智能日志诊断专家，请基于提供的日志信息进行分析。"
        )

        log_context = "## 相关日志片段：\n"
        for i, log in enumerate(context, 1):
            log_context += f"- 日志 {i}：{log['content'][:400]}\n"

        user_message = HumanMessagePromptTemplate.from_template(f"""
{log_context}
## 当前分析任务：
{query}

请生成一份结构化报告，内容包括：
1. 故障描述
2. 可能原因分析
3. 解决方案建议
输出格式请使用 Markdown。
""")

        prompt = ChatPromptTemplate.from_messages([system_message, user_message])
        return prompt.format_prompt().to_messages()

    def generate_response(self, query: str, context: List[Dict]) -> str:
        """调用 LLM 生成响应"""
        self._ensure_initialized()
        try:
            prompt = self._build_prompt(query, context)
            response = self.llm.invoke(prompt)
            logger.info(f"🧠 模型响应生成成功")
            return response
        except Exception as e:
            logger.error(f"LLM 调用失败: {e}")
            return "【错误】生成分析报告失败，请检查模型服务是否运行。"

    def query(self, query: str) -> Dict[str, Any]:
        """主入口：RAG 检索 + 模型调用"""
        logger.info(f"🟢 开始处理查询: {query}")
        self._ensure_initialized()
        log_results = self.retrieve_logs(query)
        response = self.generate_response(query, log_results)
        return {"response": response, "retrieval_stats": len(log_results)}

def get_log_system() -> TopKLogSystem:
    """全局唯一 TopKLogSystem 实例 - 延迟初始化版本"""
    global _system_instance
    with _instance_lock:
        if _system_instance is None:
            _system_instance = TopKLogSystem(
                log_path="./data/log",
                llm="deepseek-r1:7b",
                embedding_model="all-minilm:latest",  # 使用更小的嵌入模型
            )
            logger.info("✅ 已创建 TopKLogSystem 实例（延迟初始化）")
        return _system_instance

if __name__ == "__main__":
    system = get_log_system()
    query = "请分析数据库连接失败的原因"
    result = system.query(query)

    print("查询:", query)
    print("响应:", result["response"])
    print("检索数量:", result["retrieval_stats"])

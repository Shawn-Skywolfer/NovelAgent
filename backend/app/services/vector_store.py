"""
ChromaDB 向量数据库管理
用于 RAG 检索增强生成
"""

import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb.utils import embedding_functions
from app.core.config import get_settings
from typing import List, Dict, Optional, Any
import os

settings = get_settings()


class VectorStore:
    """向量存储管理器"""

    def __init__(self):
        """初始化 ChromaDB 客户端"""
        # 确保目录存在
        os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)

        # 初始化 ChromaDB 持久化客户端
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True,
            )
        )

        # 使用句子变换器进行嵌入（支持中文）
        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=settings.EMBEDDING_MODEL,
            device="cpu"
        )

        # 集合字典
        self.collections = {}

    def get_or_create_collection(self, name: str):
        """获取或创建集合"""
        if name not in self.collections:
            self.collections[name] = self.client.get_or_create_collection(
                name=name,
                embedding_function=self.embedding_function,
                metadata={"hnsw:space": "cosine"}
            )
        return self.collections[name]

    def add_documents(
        self,
        collection_name: str,
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None,
    ) -> None:
        """添加文档到向量存储"""
        collection = self.get_or_create_collection(collection_name)

        # 生成 ID
        if ids is None:
            ids = [f"{collection_name}_{i}" for i in range(len(documents))]

        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )

    def query(
        self,
        collection_name: str,
        query_texts: List[str],
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None,
        where_document: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """查询相似文档"""
        collection = self.get_or_create_collection(collection_name)

        results = collection.query(
            query_texts=query_texts,
            n_results=n_results,
            where=where,
            where_document=where_document,
        )

        return results

    def delete(
        self,
        collection_name: str,
        ids: Optional[List[str]] = None,
        where: Optional[Dict[str, Any]] = None,
    ) -> None:
        """删除文档"""
        collection = self.get_or_create_collection(collection_name)
        collection.delete(ids=ids, where=where)

    def update(
        self,
        collection_name: str,
        ids: List[str],
        documents: Optional[List[str]] = None,
        metadatas: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        """更新文档"""
        collection = self.get_or_create_collection(collection_name)
        collection.update(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )

    def get(
        self,
        collection_name: str,
        ids: Optional[List[str]] = None,
        where: Optional[Dict[str, Any]] = None,
        limit: Optional[int] = None,
    ) -> Dict[str, Any]:
        """获取文档"""
        collection = self.get_or_create_collection(collection_name)
        return collection.get(ids=ids, where=where, limit=limit)

    def delete_collection(self, collection_name: str) -> None:
        """删除集合"""
        if collection_name in self.collections:
            del self.collections[name]
        self.client.delete_collection(name=collection_name)

    def reset(self) -> None:
        """重置数据库"""
        self.client.reset()
        self.collections = {}


# 全局单例
_vector_store: Optional[VectorStore] = None


def get_vector_store() -> VectorStore:
    """获取向量存储单例"""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store


# ==================== RAG 服务 ====================
class RAGService:
    """RAG 检索增强生成服务"""

    def __init__(self, vector_store: VectorStore = None):
        self.vector_store = vector_store or get_vector_store()

    def index_project_content(self, project_id: int, content: str, metadata: Dict[str, Any]) -> None:
        """索引项目内容"""
        # 分块
        chunks = self._chunk_text(content)
        metadatas = [
            {
                **metadata,
                "project_id": project_id,
                "chunk_index": i,
            }
            for i in range(len(chunks))
        ]
        ids = [f"project_{project_id}_chunk_{i}" for i in range(len(chunks))]

        self.vector_store.add_documents(
            collection_name=f"project_{project_id}",
            documents=chunks,
            metadatas=metadatas,
            ids=ids,
        )

    def index_style_reference(self, style_id: int, content: str, metadata: Dict[str, Any]) -> None:
        """索引风格参考内容"""
        chunks = self._chunk_text(content)
        metadatas = [
            {
                **metadata,
                "style_id": style_id,
                "chunk_index": i,
            }
            for i in range(len(chunks))
        ]
        ids = [f"style_{style_id}_chunk_{i}" for i in range(len(chunks))]

        self.vector_store.add_documents(
            collection_name=f"style_{style_id}",
            documents=chunks,
            metadatas=metadatas,
            ids=ids,
        )

    def retrieve_context(
        self,
        project_id: int,
        query: str,
        n_results: int = 5,
        node_id: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """检索相关上下文"""
        where = {"project_id": project_id}
        if node_id is not None:
            where["node_id"] = node_id

        results = self.vector_store.query(
            collection_name=f"project_{project_id}",
            query_texts=[query],
            n_results=n_results,
            where=where if len(where) > 1 else None,
        )

        # 格式化结果
        contexts = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                contexts.append({
                    "content": doc,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else None,
                })

        return contexts

    def retrieve_style_examples(
        self,
        style_id: int,
        query: str,
        n_results: int = 3,
    ) -> List[Dict[str, Any]]:
        """检索风格示例"""
        results = self.vector_store.query(
            collection_name=f"style_{style_id}",
            query_texts=[query],
            n_results=n_results,
        )

        contexts = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                contexts.append({
                    "content": doc,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                })

        return contexts

    def _chunk_text(self, text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
        """文本分块"""
        chunk_size = chunk_size or settings.CHUNK_SIZE
        overlap = overlap or settings.CHUNK_OVERLAP

        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + chunk_size
            chunk = text[start:end]

            # 尝试在句子边界切分
            if end < text_length:
                last_period = chunk.rfind("。")
                last_newline = chunk.rfind("\n")
                split_pos = max(last_period, last_newline)

                if split_pos > chunk_size // 2:  # 确保块不会太小
                    chunk = text[start:start + split_pos + 1]
                    end = start + split_pos + 1

            chunks.append(chunk.strip())
            start = end - overlap

        return [c for c in chunks if c]

    def delete_project(self, project_id: int) -> None:
        """删除项目索引"""
        try:
            self.vector_store.delete_collection(f"project_{project_id}")
        except Exception:
            pass

    def delete_style(self, style_id: int) -> None:
        """删除风格索引"""
        try:
            self.vector_store.delete_collection(f"style_{style_id}")
        except Exception:
            pass


def get_rag_service() -> RAGService:
    """获取 RAG 服务单例"""
    return RAGService(get_vector_store())

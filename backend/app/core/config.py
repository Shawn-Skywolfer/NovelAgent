"""
NovelAgent - 智能小说创作助手
后端配置文件
"""

from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置"""

    # 应用基础配置
    APP_NAME: str = "NovelAgent"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True

    # API 配置
    API_HOST: str = "127.0.0.1"
    API_PORT: int = 8000
    API_PREFIX: str = "/api/v1"

    # CORS 配置
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]

    # 数据库配置
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/db/novelagent.db"

    # 向量数据库配置
    CHROMA_PERSIST_DIR: str = "./data/vectors"

    # 文件上传配置
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS: set[str] = {".txt", ".docx", ".pdf", ".epub", ".azw3"}

    # LLM 配置
    OPENAI_API_KEY: str = ""
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    DEFAULT_MODEL: str = "gpt-4o-mini"
    DEFAULT_TEMPERATURE: float = 0.7

    # 向量嵌入模型
    EMBEDDING_MODEL: str = "paraphrase-multilingual-MiniLM-L12-v2"

    # 快照配置
    SNAPSHOT_ENABLED: bool = True
    SNAPSHOT_INTERVAL: int = 60  # 秒

    # 分块配置 (RAG)
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()

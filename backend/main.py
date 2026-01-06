"""
NovelAgent - 智能小说创作助手
主应用程序入口
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import get_settings
from app.core.database import init_db, close_db
from app.api.endpoints import (
    projects,
    nodes,
    inspirations,
    characters,
    story_bible,
    style_analysis,
    llm_providers,
    generation,
    snapshots,
    models,
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    await init_db()

    # 确保上传目录存在
    import os
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs("./data/db", exist_ok=True)
    os.makedirs("./data/vectors", exist_ok=True)

    yield

    # 关闭时
    await close_db()


# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="智能小说创作助手 - 深度融合大语言模型的小说创作工具",
    lifespan=lifespan,
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 健康检查
@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


# 注册路由
app.include_router(
    projects.router,
    prefix=settings.API_PREFIX,
    tags=["projects"],
)

app.include_router(
    nodes.router,
    prefix=settings.API_PREFIX,
    tags=["nodes"],
)

app.include_router(
    inspirations.router,
    prefix=settings.API_PREFIX,
    tags=["inspirations"],
)

app.include_router(
    characters.router,
    prefix=settings.API_PREFIX,
    tags=["characters"],
)

app.include_router(
    story_bible.router,
    prefix=settings.API_PREFIX,
    tags=["story_bible"],
)

app.include_router(
    style_analysis.router,
    prefix=settings.API_PREFIX,
    tags=["style_analysis"],
)

app.include_router(
    llm_providers.router,
    prefix=settings.API_PREFIX,
    tags=["llm_providers"],
)

app.include_router(
    generation.router,
    prefix=settings.API_PREFIX,
    tags=["generation"],
)

app.include_router(
    snapshots.router,
    prefix=settings.API_PREFIX,
    tags=["snapshots"],
)

app.include_router(
    models.router,
    prefix=settings.API_PREFIX,
    tags=["models"],
)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
    )

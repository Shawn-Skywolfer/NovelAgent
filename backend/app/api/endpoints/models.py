"""
模型列表 API 端点
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import httpx
from typing import List, Dict, Any
from app.core.database import get_db
from app.models.database import LLMProvider

router = APIRouter(prefix="/models", tags=["models"])


# 常见模型列表
COMMON_MODELS = [
    # OpenAI
    {"id": "gpt-4o", "name": "GPT-4o", "provider": "OpenAI", "context": 128000},
    {"id": "gpt-4o-mini", "name": "GPT-4o Mini", "provider": "OpenAI", "context": 128000},
    {"id": "gpt-4-turbo", "name": "GPT-4 Turbo", "provider": "OpenAI", "context": 128000},
    {"id": "gpt-3.5-turbo", "name": "GPT-3.5 Turbo", "provider": "OpenAI", "context": 16385},
    # Anthropic
    {"id": "claude-3-opus-20240229", "name": "Claude 3 Opus", "provider": "Anthropic", "context": 200000},
    {"id": "claude-3-sonnet-20240229", "name": "Claude 3 Sonnet", "provider": "Anthropic", "context": 200000},
    {"id": "claude-3-haiku-20240307", "name": "Claude 3 Haiku", "provider": "Anthropic", "context": 200000},
    # Grok
    {"id": "grok-beta", "name": "Grok Beta", "provider": "Grok", "context": 128000},
    # 其他兼容模型
    {"id": "deepseek-chat", "name": "DeepSeek Chat", "provider": "DeepSeek", "context": 128000},
    {"id": "deepseek-coder", "name": "DeepSeek Coder", "provider": "DeepSeek", "context": 128000},
]


@router.get("/list")
async def list_models(
    provider_id: int = None,
    keyword: str = None,
    db: AsyncSession = Depends(get_db)
):
    """获取模型列表"""

    # 如果指定了提供商，尝试从其 API 获取模型列表
    if provider_id:
        result = await db.execute(
            select(LLMProvider).where(LLMProvider.id == provider_id)
        )
        provider = result.scalar_one_or_none()

        if provider:
            try:
                models = await fetch_models_from_provider(provider)
                if keyword:
                    models = [m for m in models if keyword.lower() in m["id"].lower() or keyword.lower() in m["name"].lower()]
                return {"models": models}
            except Exception as e:
                # 如果获取失败，返回默认列表
                pass

    # 返回常见模型列表
    models = COMMON_MODELS.copy()
    if keyword:
        models = [m for m in models if keyword.lower() in m["id"].lower() or keyword.lower() in m["name"].lower()]

    return {"models": models}


@router.get("/common")
async def list_common_models(keyword: str = None):
    """获取常见模型列表（无需配置）"""
    models = COMMON_MODELS.copy()
    if keyword:
        models = [m for m in models if keyword.lower() in m["id"].lower() or keyword.lower() in m["name"].lower()]
    return {"models": models}


@router.post("/fetch-from-provider")
async def fetch_from_provider(
    provider_id: int,
    db: AsyncSession = Depends(get_db)
):
    """从指定提供商获取最新模型列表"""
    result = await db.execute(
        select(LLMProvider).where(LLMProvider.id == provider_id)
    )
    provider = result.scalar_one_or_none()

    if not provider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Provider not found"
        )

    try:
        models = await fetch_models_from_provider(provider)
        return {"models": models}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch models: {str(e)}"
        )


async def fetch_models_from_provider(provider: LLMProvider) -> List[Dict[str, Any]]:
    """从提供商 API 获取模型列表"""

    # 尝试调用 OpenAI 兼容的 /models 接口
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # 构建正确的 URL
            base_url = provider.base_url.rstrip('/')
            models_url = f"{base_url}/models"

            response = await client.get(
                models_url,
                headers={
                    "Authorization": f"Bearer {provider.api_key}",
                }
            )

            if response.status_code == 200:
                data = response.json()
                # 标准返回格式
                models = []
                for model in data.get("data", []):
                    model_id = model.get("id", "")
                    models.append({
                        "id": model_id,
                        "name": model_id.split("/")[-1].replace("-", " ").replace("_", " ").title(),
                        "provider": provider.name,
                        "context": model.get("context_window", 128000),
                    })
                return models
            else:
                print(f"API returned status {response.status_code}: {response.text}")
    except Exception as e:
        print(f"Error fetching models: {str(e)}")

    # 如果接口调用失败，返回常见模型
    return COMMON_MODELS

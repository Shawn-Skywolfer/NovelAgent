"""
LLM 提供商管理 API 端点
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import time
from app.core.database import get_db
from app.models.database import LLMProvider
from app.models.schemas import (
    LLMProviderCreate,
    LLMProviderUpdate,
    LLMProviderResponse,
    LLMTestRequest,
    LLMTestResponse,
)
from app.services.llm_gateway import get_llm_gateway
from openai import AsyncOpenAI

router = APIRouter(prefix="/llm-providers", tags=["llm_providers"])


@router.post("/", response_model=LLMProviderResponse, status_code=status.HTTP_201_CREATED)
async def create_llm_provider(
    provider: LLMProviderCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建 LLM 提供商"""
    db_provider = LLMProvider(**provider.model_dump())

    # 如果设置为默认，取消其他默认设置
    if provider.is_default:
        result = await db.execute(
            select(LLMProvider).where(LLMProvider.is_default == True)
        )
        for p in result.scalars().all():
            p.is_default = False

    db.add(db_provider)
    await db.commit()
    await db.refresh(db_provider)

    return db_provider


@router.get("/", response_model=List[LLMProviderResponse])
async def list_llm_providers(
    db: AsyncSession = Depends(get_db)
):
    """获取所有 LLM 提供商"""
    result = await db.execute(
        select(LLMProvider)
        .order_by(LLMProvider.id)
    )
    providers = result.scalars().all()
    return providers


@router.get("/{provider_id}", response_model=LLMProviderResponse)
async def get_llm_provider(
    provider_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取 LLM 提供商详情"""
    result = await db.execute(
        select(LLMProvider).where(LLMProvider.id == provider_id)
    )
    provider = result.scalar_one_or_none()

    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="LLM provider not found"
        )

    return provider


@router.put("/{provider_id}", response_model=LLMProviderResponse)
async def update_llm_provider(
    provider_id: int,
    provider: LLMProviderUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新 LLM 提供商"""
    result = await db.execute(
        select(LLMProvider).where(LLMProvider.id == provider_id)
    )
    db_provider = result.scalar_one_or_none()

    if db_provider is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="LLM provider not found"
        )

    # 更新字段
    update_data = provider.model_dump(exclude_unset=True)

    # 如果设置为默认，取消其他默认设置
    if update_data.get("is_default"):
        result = await db.execute(
            select(LLMProvider).where(LLMProvider.is_default == True)
        )
        for p in result.scalars().all():
            if p.id != provider_id:
                p.is_default = False

    for field, value in update_data.items():
        setattr(db_provider, field, value)

    await db.commit()
    await db.refresh(db_provider)

    return db_provider


@router.delete("/{provider_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_llm_provider(
    provider_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除 LLM 提供商"""
    result = await db.execute(
        select(LLMProvider).where(LLMProvider.id == provider_id)
    )
    db_provider = result.scalar_one_or_none()

    if db_provider is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="LLM provider not found"
        )

    await db.delete(db_provider)
    await db.commit()

    return None


@router.post("/test-connection", response_model=LLMTestResponse)
async def test_llm_connection(
    request: LLMTestRequest,
    db: AsyncSession = Depends(get_db)
):
    """测试 LLM 提供商连接（使用临时配置）"""
    import time
    from openai import AsyncOpenAI

    result = await db.execute(
        select(LLMProvider).where(LLMProvider.id == request.provider_id)
    )
    provider = result.scalar_one_or_none()

    if provider is None:
        # 测试临时配置（不保存到数据库）
        try:
            client = AsyncOpenAI(
                api_key=request.api_key if hasattr(request, 'api_key') else "",
                base_url=request.base_url if hasattr(request, 'base_url') else "",
            )

            start_time = time.time()

            response = await client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=10,
            )

            latency = time.time() - start_time

            return LLMTestResponse(
                success=True,
                latency_ms=latency * 1000,
            )

        except Exception as e:
            return LLMTestResponse(
                success=False,
                error=str(e)
            )

    # 测试已有提供商
    try:
        start_time = time.time()

        client = AsyncOpenAI(
            api_key=provider.api_key,
            base_url=provider.base_url,
        )

        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=10,
        )

        latency = time.time() - start_time

        # 更新提供商状态
        provider.last_tested = time.time()
        provider.avg_latency = latency
        provider.success_rate = 1.0

        await db.commit()

        return LLMTestResponse(
            success=True,
            latency_ms=latency * 1000,
        )

    except Exception as e:
        return LLMTestResponse(
            success=False,
            error=str(e)
        )


@router.post("/test", response_model=LLMTestResponse)
async def test_llm_provider(
    request: LLMTestRequest,
    db: AsyncSession = Depends(get_db)
):
    """测试 LLM 提供商连接"""
    from datetime import datetime

    result = await db.execute(
        select(LLMProvider).where(LLMProvider.id == request.provider_id)
    )
    provider = result.scalar_one_or_none()

    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="LLM provider not found"
        )

    try:
        start_time = time.time()

        # 创建客户端并测试
        client = AsyncOpenAI(
            api_key=provider.api_key,
            base_url=provider.base_url,
        )

        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=10,
        )

        latency = time.time() - start_time

        # 更新提供商状态 - 使用 datetime 对象
        provider.last_tested = datetime.utcnow()
        provider.avg_latency = latency
        provider.success_rate = 1.0

        await db.commit()

        return LLMTestResponse(
            success=True,
            latency_ms=latency * 1000,
        )

    except Exception as e:
        # 更新失败状态 - 使用 datetime 对象
        provider.last_tested = datetime.utcnow()
        provider.success_rate = 0.0

        await db.commit()

        return LLMTestResponse(
            success=False,
            error=str(e)
        )


@router.get("/default/get")
async def get_default_llm_provider(
    db: AsyncSession = Depends(get_db)
):
    """获取默认的 LLM 提供商"""
    result = await db.execute(
        select(LLMProvider)
        .where(LLMProvider.is_default == True, LLMProvider.is_active == True)
        .limit(1)
    )
    provider = result.scalar_one_or_none()

    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No default LLM provider found"
        )

    return provider

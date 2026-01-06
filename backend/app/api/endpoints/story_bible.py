"""
Story Bible API 端点
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.database import StoryBible, Project
from app.models.schemas import (
    StoryBibleCreate,
    StoryBibleUpdate,
    StoryBibleResponse,
)

router = APIRouter(prefix="/story-bible", tags=["story_bible"])


@router.post("/", response_model=StoryBibleResponse, status_code=status.HTTP_201_CREATED)
async def create_story_bible(
    bible: StoryBibleCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建 Story Bible"""
    # 验证项目存在
    result = await db.execute(
        select(Project).where(Project.id == bible.project_id)
    )
    project = result.scalar_one_or_none()

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # 检查是否已存在
    if project.story_bible:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Story Bible already exists for this project"
        )

    db_bible = StoryBible(**bible.model_dump())
    db.add(db_bible)
    await db.commit()
    await db.refresh(db_bible)

    return db_bible


@router.get("/project/{project_id}", response_model=StoryBibleResponse)
async def get_story_bible(
    project_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取项目的 Story Bible"""
    result = await db.execute(
        select(Project).where(Project.id == project_id)
    )
    project = result.scalar_one_or_none()

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    if not project.story_bible:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Story Bible not found"
        )

    return project.story_bible


@router.put("/{bible_id}", response_model=StoryBibleResponse)
async def update_story_bible(
    bible_id: int,
    bible: StoryBibleUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新 Story Bible"""
    result = await db.execute(
        select(StoryBible).where(StoryBible.id == bible_id)
    )
    db_bible = result.scalar_one_or_none()

    if db_bible is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Story Bible not found"
        )

    # 更新字段
    update_data = bible.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_bible, field, value)

    await db.commit()
    await db.refresh(db_bible)

    return db_bible


@router.post("/{bible_id}/extract-settings")
async def extract_settings_from_content(
    bible_id: int,
    content: str,
    db: AsyncSession = Depends(get_db)
):
    """从内容中提取并更新设定"""
    result = await db.execute(
        select(StoryBible).where(StoryBible.id == bible_id)
    )
    bible = result.scalar_one_or_none()

    if bible is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Story Bible not found"
        )

    # 使用 LLM 提取设定
    from app.services.llm_gateway import get_llm_gateway, get_default_provider

    provider = await get_default_provider(db)
    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No LLM provider configured"
        )

    llm_gateway = get_llm_gateway()
    extracted = await llm_gateway.extract_settings(
        content=content,
        provider=provider,
    )

    # 更新 auto_extracted_settings
    bible.auto_extracted_settings = extracted

    await db.commit()
    await db.refresh(bible)

    return extracted

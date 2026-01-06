"""
角色管理 API 端点
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.core.database import get_db
from app.models.database import Character, Project
from app.models.schemas import (
    CharacterCreate,
    CharacterUpdate,
    CharacterResponse,
    CharacterChatRequest,
    CharacterChatResponse,
)
from app.services.llm_gateway import get_llm_gateway, get_default_provider

router = APIRouter(prefix="/characters", tags=["characters"])


@router.post("/", response_model=CharacterResponse, status_code=status.HTTP_201_CREATED)
async def create_character(
    character: CharacterCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建新角色"""
    # 验证项目存在
    result = await db.execute(
        select(Project).where(Project.id == character.project_id)
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    db_character = Character(**character.model_dump())
    db.add(db_character)
    await db.commit()
    await db.refresh(db_character)

    return db_character


@router.get("/project/{project_id}", response_model=List[CharacterResponse])
async def list_characters(
    project_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取项目的角色列表"""
    result = await db.execute(
        select(Character)
        .where(Character.project_id == project_id)
        .order_by(Character.name)
    )
    characters = result.scalars().all()

    return characters


@router.get("/{character_id}", response_model=CharacterResponse)
async def get_character(
    character_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取角色详情"""
    result = await db.execute(
        select(Character).where(Character.id == character_id)
    )
    character = result.scalar_one_or_none()

    if character is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Character not found"
        )

    return character


@router.put("/{character_id}", response_model=CharacterResponse)
async def update_character(
    character_id: int,
    character: CharacterUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新角色"""
    result = await db.execute(
        select(Character).where(Character.id == character_id)
    )
    db_character = result.scalar_one_or_none()

    if db_character is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Character not found"
        )

    # 更新字段
    update_data = character.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_character, field, value)

    await db.commit()
    await db.refresh(db_character)

    return db_character


@router.delete("/{character_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_character(
    character_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除角色"""
    result = await db.execute(
        select(Character).where(Character.id == character_id)
    )
    db_character = result.scalar_one_or_none()

    if db_character is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Character not found"
        )

    await db.delete(db_character)
    await db.commit()

    return None


@router.post("/{character_id}/chat", response_model=CharacterChatResponse)
async def chat_with_character(
    character_id: int,
    request: CharacterChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """与角色聊天（角色沙盒）"""
    result = await db.execute(
        select(Character).where(Character.id == character_id)
    )
    character = result.scalar_one_or_none()

    if character is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Character not found"
        )

    # 获取 LLM 提供商
    provider = await get_default_provider(db)
    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No LLM provider configured"
        )

    # 构建角色档案
    profile = f"""角色名：{character.name}
角色定位：{character.role or '未设定'}
外貌：{character.appearance or '未设定'}
性格：{character.personality or '未设定'}
背景：{character.background or '未设定'}
说话风格：{character.voice_profile or '未设定'}
"""

    # 转换聊天历史
    chat_history = [
        {"role": msg.role, "content": msg.content}
        for msg in request.messages
    ]

    # 获取最后一条用户消息
    user_message = request.messages[-1].content if request.messages else ""

    # 生成回复
    llm_gateway = get_llm_gateway()
    response = await llm_gateway.character_chat(
        character_name=character.name,
        character_profile=profile,
        chat_history=chat_history[:-1],
        user_message=user_message,
        provider=provider,
        temperature=request.temperature,
    )

    return CharacterChatResponse(
        response=response,
        character_name=character.name
    )


@router.post("/{character_id}/save-voice")
async def save_voice_profile(
    character_id: int,
    chat_history: List[dict],
    db: AsyncSession = Depends(get_db)
):
    """保存聊天结果为角色语音包"""
    result = await db.execute(
        select(Character).where(Character.id == character_id)
    )
    character = result.scalar_one_or_none()

    if character is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Character not found"
        )

    # 提取对话风格
    user_messages = [msg["content"] for msg in chat_history if msg["role"] == "user"]
    assistant_messages = [msg["content"] for msg in chat_history if msg["role"] == "assistant"]

    if assistant_messages:
        # 分析 AI 回复的模式
        import re
        from collections import Counter

        # 提取常见词汇
        all_words = []
        for msg in assistant_messages:
            all_words.extend(re.findall(r'[\u4e00-\u9fff]+', msg))

        common_words = Counter(all_words).most_common(20)

        character.voice_profile = f"""基于对话生成的语音包：
常见用语：{', '.join([w for w, c in common_words[:10]])}
平均句长：{sum(len(m) for m in assistant_messages) / len(assistant_messages):.1f} 字
对话轮次：{len(assistant_messages)}"""

        await db.commit()
        await db.refresh(character)

    return {"message": "Voice profile saved"}

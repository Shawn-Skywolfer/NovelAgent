"""
内容生成 API 端点
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.database import Project, PlotNode
from app.models.schemas import (
    PolishRequest,
    PolishResponse,
    GenerateRequest,
    GenerateResponse,
)
from app.services.llm_gateway import get_llm_gateway, get_default_provider
from app.services.style_engine import get_style_analyzer
import json

router = APIRouter(prefix="/generation", tags=["generation"])


@router.post("/polish", response_model=PolishResponse)
async def polish_text(
    request: PolishRequest,
    db: AsyncSession = Depends(get_db)
):
    """润色文本"""
    provider = await get_default_provider(db)
    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No LLM provider configured"
        )

    llm_gateway = get_llm_gateway()
    result = await llm_gateway.polish_text(
        text=request.text,
        mode=request.mode,
        provider=provider,
    )

    return PolishResponse(
        original=request.text,
        polished=result.get("polished", ""),
        changes=result.get("changes", [])
    )


@router.post("/outline")
async def generate_outline(
    project_id: int,
    prompt: str,
    db: AsyncSession = Depends(get_db)
):
    """生成章节大纲"""
    # 获取项目
    result = await db.execute(
        select(Project).where(Project.id == project_id)
    )
    project = result.scalar_one_or_none()

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    provider = await get_default_provider(db)
    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No LLM provider configured"
        )

    # 构建项目上下文
    project_context = {
        "name": project.name,
        "description": project.description,
        "genre": project.genre,
        "pov": project.pov,
    }

    # 获取 Story Bible
    if project.story_bible:
        project_context["world_settings"] = project.story_bible.world_settings
        project_context["characters"] = [
            {"name": c.name, "role": c.role}
            for c in project.characters
        ]

    llm_gateway = get_llm_gateway()
    outline = await llm_gateway.generate_outline(
        prompt=prompt,
        project_context=project_context,
        provider=provider,
    )

    return outline


@router.post("/rewrite-perspective")
async def rewrite_perspective(
    text: str,
    perspective: str,  # first, third_limited, third_omniscient
    project_id: int = None,
    db: AsyncSession = Depends(get_db)
):
    """多视角重写"""
    provider = await get_default_provider(db)
    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No LLM provider configured"
        )

    perspective_guide = {
        "first": "第一人称（我）",
        "third_limited": "第三人称限知（他/她，只知一人视角）",
        "third_omniscient": "第三人称全知（他/她，知晓所有角色想法）",
    }

    system_prompt = f"""你是一位视角转换专家。请将以下内容改写为{perspective_guide.get(perspective, perspective)}视角。

注意：
1. 保持原有情节不变
2. 只改变叙述视角
3. 调整代词和内心描写的呈现方式

直接返回改写后的内容，不要解释。"""

    llm_gateway = get_llm_gateway()
    result = await llm_gateway.chat_completion(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
        ],
        provider=provider,
        temperature=0.5,
    )

    return {"original": text, "rewritten": result, "perspective": perspective}


@router.post("/dialogue-enhance")
async def enhance_dialogue(
    text: str,
    character_name: str = None,
    character_profile: str = None,
    db: AsyncSession = Depends(get_db)
):
    """对话增强"""
    provider = await get_default_provider(db)
    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No LLM provider configured"
        )

    system_prompt = "你是对话优化专家。请优化以下对话，使其更自然、更生动。"
    if character_name and character_profile:
        system_prompt += f"\n\n角色：{character_name}\n设定：{character_profile}"

    system_prompt += """

优化要点：
1. 每个角色应有独特的说话方式
2. 添加动作和神态描写
3. 避免过于直白的说明
4. 使用打断、停顿、语气词增强真实感

返回 JSON 格式：
{
    "enhanced": "优化后的对话",
    "changes": ["修改说明"]
}"""

    llm_gateway = get_llm_gateway()
    result = await llm_gateway.chat_completion(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
        ],
        provider=provider,
        temperature=0.7,
    )

    try:
        parsed = json.loads(result)
        return parsed
    except json.JSONDecodeError:
        return {"enhanced": result, "changes": ["无法解析格式"]}


@router.post("/conflict-suggestions")
async def get_conflict_suggestions(
    node_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取冲突点建议"""
    result = await db.execute(
        select(PlotNode).where(PlotNode.id == node_id)
    )
    node = result.scalar_one_or_none()

    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    provider = await get_default_provider(db)
    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No LLM provider configured"
        )

    system_prompt = """你是剧情冲突专家。请根据提供的章节大纲，建议可以增加的冲突点。

返回 JSON 格式：
{
    "current_tension": "当前张力评估",
    "suggested_conflicts": [
        {
            "type": "内部/外部/人际",
            "description": "冲突描述",
            "implementation": "如何实现"
        }
    ]
}"""

    prompt = f"""章节：{node.title}
概要：{node.summary or '无'}
目标：{node.goals or []}"""

    llm_gateway = get_llm_gateway()
    result = await llm_gateway.chat_completion(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        provider=provider,
        temperature=0.8,
    )

    try:
        return json.loads(result)
    except json.JSONDecodeError:
        return {
            "current_tension": "无法分析",
            "suggested_conflicts": []
        }

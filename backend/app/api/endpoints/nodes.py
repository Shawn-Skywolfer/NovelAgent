"""
情节节点相关 API 端点
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.core.database import get_db
from app.models.database import PlotNode, Project, Inspiration, StyleAnalysis
from app.models.schemas import (
    PlotNodeCreate,
    PlotNodeUpdate,
    PlotNodeResponse,
    GenerateRequest,
    GenerateResponse,
)
from app.services.llm_gateway import get_llm_gateway, get_default_provider
# from app.services.vector_store import get_rag_service  # Temporarily disabled

router = APIRouter(prefix="/nodes", tags=["nodes"])


@router.post("/", response_model=PlotNodeResponse, status_code=status.HTTP_201_CREATED)
async def create_node(
    node: PlotNodeCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建新节点"""
    # 验证项目存在
    result = await db.execute(
        select(Project).where(Project.id == node.project_id)
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # 验证父节点存在
    if node.parent_id:
        result = await db.execute(
            select(PlotNode).where(PlotNode.id == node.parent_id)
        )
        if result.scalar_one_or_none() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Parent node not found"
            )

    db_node = PlotNode(**node.model_dump())
    db.add(db_node)
    await db.commit()
    await db.refresh(db_node)

    return db_node


@router.get("/project/{project_id}", response_model=List[PlotNodeResponse])
async def list_nodes(
    project_id: int,
    parent_id: int = None,
    db: AsyncSession = Depends(get_db)
):
    """获取项目的节点列表"""
    query = select(PlotNode).where(PlotNode.project_id == project_id)

    if parent_id is not None:
        query = query.where(PlotNode.parent_id == parent_id)
    else:
        query = query.where(PlotNode.parent_id.is_(None))

    query = query.order_by(PlotNode.order)

    result = await db.execute(query)
    nodes = result.scalars().all()

    return nodes


@router.get("/{node_id}", response_model=PlotNodeResponse)
async def get_node(
    node_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取节点详情"""
    result = await db.execute(
        select(PlotNode).where(PlotNode.id == node_id)
    )
    node = result.scalar_one_or_none()

    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    return node


@router.put("/{node_id}", response_model=PlotNodeResponse)
async def update_node(
    node_id: int,
    node: PlotNodeUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新节点"""
    result = await db.execute(
        select(PlotNode).where(PlotNode.id == node_id)
    )
    db_node = result.scalar_one_or_none()

    if db_node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    # 更新字段
    update_data = node.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_node, field, value)

    # 计算字数
    if db_node.content:
        db_node.word_count_actual = len(db_node.content)

    await db.commit()
    await db.refresh(db_node)

    return db_node


@router.delete("/{node_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_node(
    node_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除节点"""
    result = await db.execute(
        select(PlotNode).where(PlotNode.id == node_id)
    )
    db_node = result.scalar_one_or_none()

    if db_node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    await db.delete(db_node)
    await db.commit()

    return None


@router.post("/{node_id}/generate", response_model=GenerateResponse)
async def generate_node_content(
    node_id: int,
    request: GenerateRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """生成节点内容"""
    # 获取节点
    result = await db.execute(
        select(PlotNode).where(PlotNode.id == node_id)
    )
    node = result.scalar_one_or_none()

    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    # 获取项目信息
    result = await db.execute(
        select(Project).where(Project.id == node.project_id)
    )
    project = result.scalar_one_or_none()

    # 获取 LLM 提供商
    provider = None
    if request.provider_id:
        result = await db.execute(
            select(StyleAnalysis).where(StyleAnalysis.id == request.provider_id)
        )
        provider = result.scalar_one_or_none()
    else:
        provider = await get_default_provider(db)

    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No LLM provider configured"
        )

    # 获取上下文 (暂时禁用 RAG)
    # rag_service = get_rag_service()
    # contexts = await rag_service.retrieve_context(
    #     project_id=node.project_id,
    #     query=f"{node.title} {node.summary or ''}",
    #     n_results=3,
    # )
    # context_text = "\n\n".join([c["content"] for c in contexts])
    context_text = ""  # 暂时使用空上下文

    # 获取风格指导
    style_guide = ""
    if project.style_reference_id:
        result = await db.execute(
            select(StyleAnalysis).where(StyleAnalysis.id == project.style_reference_id)
        )
        style_analysis = result.scalar_one_or_none()
        if style_analysis:
            from app.services.style_engine import get_style_analyzer
            analyzer = get_style_analyzer()
            style_data = {
                "source_file": style_analysis.source_file,
                "source_type": style_analysis.source_type,
                "sentence_length_avg": style_analysis.sentence_length_avg,
                "pacing_style": style_analysis.pacing_style,
                "tense": style_analysis.tense,
                "style_tags": style_analysis.style_tags,
            }
            style_guide = analyzer.generate_style_prompt(style_data)

    # 构建生成提示词
    prompt = f"""请根据以下大纲生成章节内容：

章节标题：{node.title}
章节概要：{node.summary or '无'}
"""

    if node.goals:
        prompt += f"\n本章目标：\n" + "\n".join([f"- {g}" for g in node.goals])

    if node.constraints:
        prompt += f"\n约束条件：\n" + "\n".join([f"- {c}" for c in node.constraints])

    # 生成内容
    llm_gateway = get_llm_gateway()
    content = await llm_gateway.generate_story(
        prompt=prompt,
        context=context_text,
        style_guide=style_guide,
        provider=provider,
        model=request.model,
        temperature=request.temperature,
        max_tokens=request.max_tokens,
    )

    # 更新节点
    node.content = content
    node.word_count_actual = len(content)
    node.status = "completed"

    await db.commit()
    await db.refresh(node)

    # 索引生成的内容 (暂时禁用)
    # if content:
    #     rag_service.index_project_content(
    #         project_id=node.project_id,
    #         content=content,
    #         metadata={
    #             "node_id": node.id,
    #             "title": node.title,
    #             "type": "generated_content",
    #         }
    #     )

    return GenerateResponse(
        task_id=node.id,
        status="completed",
        content=content
    )


@router.post("/{node_id}/analyze-tension")
async def analyze_node_tension(
    node_id: int,
    db: AsyncSession = Depends(get_db)
):
    """分析节点张力"""
    result = await db.execute(
        select(PlotNode).where(PlotNode.id == node_id)
    )
    node = result.scalar_one_or_none()

    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )

    if not node.content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Node has no content to analyze"
        )

    provider = await get_default_provider(db)
    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No LLM provider configured"
        )

    llm_gateway = get_llm_gateway()
    analysis = await llm_gateway.analyze_tension(
        content=node.content,
        provider=provider,
    )

    # 更新节点
    node.tension_level = analysis.get("tension_level", 0.5)
    node.conflict_points = analysis.get("conflict_points", [])

    await db.commit()

    return analysis

"""
快照（版本控制）API 端点
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import json
from datetime import datetime
from app.core.database import get_db
from app.models.database import Snapshot, Project, PlotNode, Inspiration, Character, StoryBible
from app.models.schemas import (
    SnapshotCreate,
    SnapshotResponse,
)

router = APIRouter(prefix="/snapshots", tags=["snapshots"])


async def _serialize_project(project: Project) -> dict:
    """序列化项目状态"""
    # 获取所有节点
    nodes_result = await select(PlotNode).where(PlotNode.project_id == project.id)
    nodes = (await nodes_result).scalars().all()

    # 获取所有灵感
    inspirations_result = await select(Inspiration).where(Inspiration.project_id == project.id)
    inspirations = (await inspirations_result).scalars().all()

    # 获取所有角色
    characters_result = await select(Character).where(Character.project_id == project.id)
    characters = (await characters_result).scalars().all()

    # 构建 JSON 状态
    state = {
        "project": {
            "id": project.id,
            "name": project.name,
            "description": project.description,
            "status": project.status.value,
            "genre": project.genre,
            "target_word_count": project.target_word_count,
            "current_word_count": project.current_word_count,
            "pov": project.pov,
            "style_reference_id": project.style_reference_id,
        },
        "nodes": [
            {
                "id": n.id,
                "title": n.title,
                "summary": n.summary,
                "content": n.content,
                "node_type": n.node_type.value,
                "status": n.status.value,
                "order": n.order,
                "parent_id": n.parent_id,
                "goals": n.goals,
                "constraints": n.constraints,
                "tension_level": n.tension_level,
            }
            for n in nodes
        ],
        "inspirations": [
            {
                "id": i.id,
                "title": i.title,
                "content": i.content,
                "category": i.category,
                "tags": i.tags,
                "is_used": i.is_used,
            }
            for i in inspirations
        ],
        "characters": [
            {
                "id": c.id,
                "name": c.name,
                "role": c.role,
                "appearance": c.appearance,
                "personality": c.personality,
                "background": c.background,
                "speech_pattern": c.speech_pattern,
                "voice_profile": c.voice_profile,
                "relationships": c.relationships,
                "current_status": c.current_status,
            }
            for c in characters
        ],
        "timestamp": datetime.utcnow().isoformat(),
    }

    # 添加 Story Bible
    if project.story_bible:
        state["story_bible"] = {
            "id": project.story_bible.id,
            "world_settings": project.story_bible.world_settings,
            "magic_system": project.story_bible.magic_system,
            "technology_level": project.story_bible.technology_level,
            "timeline": project.story_bible.timeline,
            "factions": project.story_bible.factions,
            "rules_constraints": project.story_bible.rules_constraints,
        }

    return state


@router.post("/", response_model=SnapshotResponse, status_code=status.HTTP_201_CREATED)
async def create_snapshot(
    snapshot: SnapshotCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建项目快照"""
    # 验证项目存在
    result = await db.execute(
        select(Project).where(Project.id == snapshot.project_id)
    )
    project = result.scalar_one_or_none()

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # 序列化项目状态
    project_state = await _serialize_project(project)

    # 创建快照
    db_snapshot = Snapshot(
        project_id=snapshot.project_id,
        label=snapshot.label,
        description=snapshot.description,
        project_state=project_state,
    )

    db.add(db_snapshot)
    await db.commit()
    await db.refresh(db_snapshot)

    return db_snapshot


@router.get("/project/{project_id}", response_model=List[SnapshotResponse])
async def list_snapshots(
    project_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取项目的快照列表"""
    # 验证项目存在
    result = await db.execute(
        select(Project).where(Project.id == project_id)
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    result = await db.execute(
        select(Snapshot)
        .where(Snapshot.project_id == project_id)
        .order_by(Snapshot.created_at.desc())
    )
    snapshots = result.scalars().all()

    return snapshots


@router.get("/{snapshot_id}", response_model=SnapshotResponse)
async def get_snapshot(
    snapshot_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取快照详情"""
    result = await db.execute(
        select(Snapshot).where(Snapshot.id == snapshot_id)
    )
    snapshot = result.scalar_one_or_none()

    if snapshot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Snapshot not found"
        )

    return snapshot


@router.post("/{snapshot_id}/restore")
async def restore_snapshot(
    snapshot_id: int,
    db: AsyncSession = Depends(get_db)
):
    """从快照恢复项目"""
    result = await db.execute(
        select(Snapshot).where(Snapshot.id == snapshot_id)
    )
    snapshot = result.scalar_one_or_none()

    if snapshot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Snapshot not found"
        )

    # 获取项目
    result = await db.execute(
        select(Project).where(Project.id == snapshot.project_id)
    )
    project = result.scalar_one_or_none()

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # 先创建当前状态的快照（用于撤销）
    current_state = await _serialize_project(project)
    undo_snapshot = Snapshot(
        project_id=project.id,
        label=f"恢复前自动快照 ({datetime.utcnow().strftime('%Y-%m-%d %H:%M')})",
        description=f"在恢复到「{snapshot.label}」之前自动创建",
        project_state=current_state,
    )
    db.add(undo_snapshot)

    # 恢复项目状态
    state = snapshot.project_state

    # 恢复项目基本信息
    for key, value in state["project"].items():
        if key != "id" and hasattr(project, key):
            setattr(project, key, value)

    # 删除现有节点
    result = await db.execute(
        select(PlotNode).where(PlotNode.project_id == project.id)
    )
    for node in result.scalars().all():
        await db.delete(node)

    # 恢复节点
    for node_data in state.get("nodes", []):
        node = PlotNode(
            project_id=project.id,
            **{k: v for k, v in node_data.items() if k != "id"}
        )
        db.add(node)

    # 删除并恢复灵感（类似处理）
    result = await db.execute(
        select(Inspiration).where(Inspiration.project_id == project.id)
    )
    for insp in result.scalars().all():
        await db.delete(insp)

    for insp_data in state.get("inspirations", []):
        insp = Inspiration(
            project_id=project.id,
            **{k: v for k, v in insp_data.items() if k != "id"}
        )
        db.add(insp)

    # 删除并恢复角色
    result = await db.execute(
        select(Character).where(Character.project_id == project.id)
    )
    for char in result.scalars().all():
        await db.delete(char)

    for char_data in state.get("characters", []):
        char = Character(
            project_id=project.id,
            **{k: v for k, v in char_data.items() if k != "id"}
        )
        db.add(char)

    await db.commit()

    return {
        "message": "Project restored from snapshot",
        "snapshot_id": snapshot_id,
        "undo_snapshot_id": undo_snapshot.id,
    }


@router.delete("/{snapshot_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_snapshot(
    snapshot_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除快照"""
    result = await db.execute(
        select(Snapshot).where(Snapshot.id == snapshot_id)
    )
    snapshot = result.scalar_one_or_none()

    if snapshot is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Snapshot not found"
        )

    await db.delete(snapshot)
    await db.commit()

    return None

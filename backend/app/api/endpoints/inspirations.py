"""
灵感管理 API 端点
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.core.database import get_db
from app.models.database import Inspiration, Project
from app.models.schemas import (
    InspirationCreate,
    InspirationUpdate,
    InspirationResponse,
)

router = APIRouter(prefix="/inspirations", tags=["inspirations"])


@router.post("/", response_model=InspirationResponse, status_code=status.HTTP_201_CREATED)
async def create_inspiration(
    inspiration: InspirationCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建新灵感"""
    # 验证项目存在
    result = await db.execute(
        select(Project).where(Project.id == inspiration.project_id)
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    db_inspiration = Inspiration(**inspiration.model_dump())
    db.add(db_inspiration)
    await db.commit()
    await db.refresh(db_inspiration)

    return db_inspiration


@router.get("/project/{project_id}", response_model=List[InspirationResponse])
async def list_inspirations(
    project_id: int,
    category: str = None,
    is_used: bool = None,
    db: AsyncSession = Depends(get_db)
):
    """获取项目的灵感列表"""
    query = select(Inspiration).where(Inspiration.project_id == project_id)

    if category:
        query = query.where(Inspiration.category == category)
    if is_used is not None:
        query = query.where(Inspiration.is_used == is_used)

    query = query.order_by(Inspiration.created_at.desc())

    result = await db.execute(query)
    inspirations = result.scalars().all()

    return inspirations


@router.get("/{inspiration_id}", response_model=InspirationResponse)
async def get_inspiration(
    inspiration_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取灵感详情"""
    result = await db.execute(
        select(Inspiration).where(Inspiration.id == inspiration_id)
    )
    inspiration = result.scalar_one_or_none()

    if inspiration is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inspiration not found"
        )

    return inspiration


@router.put("/{inspiration_id}", response_model=InspirationResponse)
async def update_inspiration(
    inspiration_id: int,
    inspiration: InspirationUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新灵感"""
    result = await db.execute(
        select(Inspiration).where(Inspiration.id == inspiration_id)
    )
    db_inspiration = result.scalar_one_or_none()

    if db_inspiration is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inspiration not found"
        )

    # 更新字段
    update_data = inspiration.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_inspiration, field, value)

    await db.commit()
    await db.refresh(db_inspiration)

    return db_inspiration


@router.delete("/{inspiration_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_inspiration(
    inspiration_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除灵感"""
    result = await db.execute(
        select(Inspiration).where(Inspiration.id == inspiration_id)
    )
    db_inspiration = result.scalar_one_or_none()

    if db_inspiration is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inspiration not found"
        )

    await db.delete(db_inspiration)
    await db.commit()

    return None


@router.post("/{inspiration_id}/attach/{node_id}")
async def attach_inspiration_to_node(
    inspiration_id: int,
    node_id: int,
    db: AsyncSession = Depends(get_db)
):
    """将灵感关联到节点"""
    result = await db.execute(
        select(Inspiration).where(Inspiration.id == inspiration_id)
    )
    inspiration = result.scalar_one_or_none()

    if inspiration is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inspiration not found"
        )

    # 更新 used_in_nodes 列表
    if inspiration.used_in_nodes is None:
        inspiration.used_in_nodes = []

    if node_id not in inspiration.used_in_nodes:
        inspiration.used_in_nodes.append(node_id)

    await db.commit()
    await db.refresh(inspiration)

    return {"message": "Inspiration attached to node"}

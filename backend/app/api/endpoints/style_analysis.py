"""
风格分析 API 端点
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import os
import uuid
from app.core.database import get_db
from app.core.config import get_settings
from app.models.database import StyleAnalysis, Project
from app.models.schemas import StyleAnalysisResponse, StyleAnalysisCreate
from app.services.style_engine import get_style_analyzer
# from app.services.vector_store import get_rag_service  # Temporarily disabled

router = APIRouter(prefix="/style", tags=["style_analysis"])
settings = get_settings()
analyzer = get_style_analyzer()


@router.post("/upload", response_model=StyleAnalysisResponse, status_code=status.HTTP_201_CREATED)
async def upload_style_reference(
    file: UploadFile = File(...),
    project_id: int = None,
    db: AsyncSession = Depends(get_db)
):
    """上传风格参考文件并分析"""
    # 验证文件扩展名
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Allowed: {settings.ALLOWED_EXTENSIONS}"
        )

    # 保存文件
    file_id = str(uuid.uuid4())
    filename = f"{file_id}{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, filename)

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    # 分析风格
    try:
        analysis_result = analyzer.analyze(file_path)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Style analysis failed: {str(e)}"
        )

    # 保存到数据库
    db_analysis = StyleAnalysis(
        source_file=file_path,
        source_type=analysis_result["source_type"],
        sentence_length_avg=analysis_result["sentence_length_avg"],
        sentence_length_std=analysis_result["sentence_length_std"],
        paragraph_length_avg=analysis_result["paragraph_length_avg"],
        metaphor_usage=analysis_result["metaphor_usage"],
        dialogue_ratio=analysis_result["dialogue_ratio"],
        description_ratio=analysis_result["description_ratio"],
        pacing_style=analysis_result["pacing_style"],
        tense=analysis_result["tense"],
        style_tags=analysis_result["style_tags"],
        writing_patterns=analysis_result["writing_patterns"],
    )

    db.add(db_analysis)
    await db.commit()
    await db.refresh(db_analysis)

    # 如果指定了项目，关联到项目
    if project_id:
        result = await db.execute(
            select(Project).where(Project.id == project_id)
        )
        project = result.scalar_one_or_none()
        if project:
            project.style_reference_id = db_analysis.id
            await db.commit()

    # 索引风格参考内容 (暂时禁用)
    # try:
    #     text, _ = analyzer.parser.parse_file(file_path)
    #     rag_service = get_rag_service()
    #     rag_service.index_style_reference(
    #         style_id=db_analysis.id,
    #         content=text,
    #         metadata={
    #             "source_file": file.filename,
    #             "source_type": analysis_result["source_type"],
    #             "pacing_style": analysis_result["pacing_style"],
    #         }
    #     )
    # except Exception as e:
    #     # 索引失败不影响主流程
    #     pass

    return db_analysis


@router.get("/{analysis_id}", response_model=StyleAnalysisResponse)
async def get_style_analysis(
    analysis_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取风格分析结果"""
    result = await db.execute(
        select(StyleAnalysis).where(StyleAnalysis.id == analysis_id)
    )
    analysis = result.scalar_one_or_none()

    if analysis is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Style analysis not found"
        )

    return analysis


@router.get("/", response_model=list[StyleAnalysisResponse])
async def list_style_analyses(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """获取所有风格分析"""
    result = await db.execute(
        select(StyleAnalysis)
        .offset(skip)
        .limit(limit)
        .order_by(StyleAnalysis.created_at.desc())
    )
    analyses = result.scalars().all()
    return analyses


@router.delete("/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_style_analysis(
    analysis_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除风格分析"""
    result = await db.execute(
        select(StyleAnalysis).where(StyleAnalysis.id == analysis_id)
    )
    analysis = result.scalar_one_or_none()

    if analysis is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Style analysis not found"
        )

    # 删除文件
    if os.path.exists(analysis.source_file):
        os.remove(analysis.source_file)

    # 删除向量索引 (暂时禁用)
    # rag_service = get_rag_service()
    # rag_service.delete_style(analysis_id)

    await db.delete(analysis)
    await db.commit()

    return None

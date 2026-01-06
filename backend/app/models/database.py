"""
NovelAgent 数据库模型
使用 SQLAlchemy ORM
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, JSON, Enum
)
from sqlalchemy.orm import relationship, declarative_base
import enum

Base = declarative_base()


class ProjectStatus(enum.Enum):
    """项目状态"""
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class NodeStatus(enum.Enum):
    """节点状态"""
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SKIPPED = "skipped"


class NodeType(enum.Enum):
    """节点类型"""
    CHAPTER = "chapter"
    SCENE = "scene"
    BRANCH = "branch"
    ENDING = "ending"


class Project(Base):
    """小说项目"""
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(Enum(ProjectStatus), default=ProjectStatus.DRAFT)
    genre = Column(String(100), nullable=True)
    target_word_count = Column(Integer, nullable=True)
    current_word_count = Column(Integer, default=0)

    # 风格配置
    style_reference_id = Column(Integer, ForeignKey("style_analyses.id"), nullable=True)
    pov = Column(String(50), default="third_limited")  # 第一人称、第三人称全知、第三人称限知

    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    style_analysis = relationship("StyleAnalysis", back_populates="projects")
    nodes = relationship("PlotNode", back_populates="project", cascade="all, delete-orphan")
    inspirations = relationship("Inspiration", back_populates="project", cascade="all, delete-orphan")
    story_bible = relationship("StoryBible", back_populates="project", uselist=False)
    characters = relationship("Character", back_populates="project", cascade="all, delete-orphan")
    snapshots = relationship("Snapshot", back_populates="project", cascade="all, delete-orphan")


class StyleAnalysis(Base):
    """风格分析结果"""
    __tablename__ = "style_analyses"

    id = Column(Integer, primary_key=True, index=True)
    source_file = Column(String(255), nullable=False)
    source_type = Column(String(50), nullable=False)

    # 风格特征
    sentence_length_avg = Column(Float, nullable=True)
    sentence_length_std = Column(Float, nullable=True)
    paragraph_length_avg = Column(Float, nullable=True)

    # 修辞偏好
    metaphor_usage = Column(Float, default=0.0)  # 比喻使用频率
    dialogue_ratio = Column(Float, default=0.0)   # 对话占比
    description_ratio = Column(Float, default=0.0)  # 描写占比

    # 叙事风格
    pacing_style = Column(String(50), nullable=True)  # fast, medium, slow
    tense = Column(String(20), default="past")  # past, present

    # 风格描述 (JSON格式)
    style_tags = Column(JSON, nullable=True)
    writing_patterns = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    projects = relationship("Project", back_populates="style_analysis")
    characters = relationship("Character", back_populates="style_analysis")


class PlotNode(Base):
    """情节节点"""
    __tablename__ = "plot_nodes"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("plot_nodes.id"), nullable=True)

    title = Column(String(255), nullable=False)
    summary = Column(Text, nullable=True)
    content = Column(Text, nullable=True)  # 生成的内容

    node_type = Column(Enum(NodeType), default=NodeType.CHAPTER)
    status = Column(Enum(NodeStatus), default=NodeStatus.PLANNED)
    order = Column(Integer, default=0)

    # 目标设定
    goals = Column(JSON, nullable=True)  # 节点目标列表
    constraints = Column(JSON, nullable=True)  # 约束条件

    # 张力分析
    tension_level = Column(Float, default=0.5)  # 0-1, 张力等级
    conflict_points = Column(JSON, nullable=True)  # 冲突点列表

    # 分支
    is_branch_point = Column(Boolean, default=False)
    branch_condition = Column(Text, nullable=True)

    # 生成配置
    assigned_inspirations = Column(JSON, nullable=True)  # 关联的灵感ID列表
    word_count_target = Column(Integer, nullable=True)
    word_count_actual = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    project = relationship("Project", back_populates="nodes")
    parent = relationship("PlotNode", remote_side=[id], backref="children")
    versions = relationship("NodeVersion", back_populates="node", cascade="all, delete-orphan")


class NodeVersion(Base):
    """节点版本 (用于A/B测试)"""
    __tablename__ = "node_versions"

    id = Column(Integer, primary_key=True, index=True)
    node_id = Column(Integer, ForeignKey("plot_nodes.id"), nullable=False)
    version_label = Column(String(50), nullable=False)  # "A", "B", "final"
    content = Column(Text, nullable=False)
    is_selected = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    node = relationship("PlotNode", back_populates="versions")


class Inspiration(Base):
    """灵感碎片"""
    __tablename__ = "inspirations"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(50), nullable=True)  # dialogue, scene, character, plot_twist, etc.
    tags = Column(JSON, nullable=True)

    # 状态
    is_used = Column(Boolean, default=False)
    used_in_nodes = Column(JSON, nullable=True)  # 使用此灵感的节点ID列表

    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    project = relationship("Project", back_populates="inspirations")


class StoryBible(Base):
    """世界观设定集"""
    __tablename__ = "story_bibles"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    # 世界设定
    world_settings = Column(JSON, nullable=True)
    magic_system = Column(JSON, nullable=True)
    technology_level = Column(String(100), nullable=True)
    geography = Column(JSON, nullable=True)

    # 历史与背景
    timeline = Column(JSON, nullable=True)
    history_events = Column(JSON, nullable=True)
    factions = Column(JSON, nullable=True)

    # 规则与限制
    rules_constraints = Column(JSON, nullable=True)

    # 自动更新追踪
    auto_extracted_settings = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    project = relationship("Project", back_populates="story_bible")


class Character(Base):
    """角色设定"""
    __tablename__ = "characters"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    style_analysis_id = Column(Integer, ForeignKey("style_analyses.id"), nullable=True)

    name = Column(String(100), nullable=False)
    role = Column(String(50), nullable=True)  # protagonist, antagonist, supporting

    # 外貌与性格
    appearance = Column(Text, nullable=True)
    personality = Column(JSON, nullable=True)  # 性格标签、特征
    background = Column(Text, nullable=True)

    # 对话风格
    speech_pattern = Column(JSON, nullable=True)  # 口癖、语气、习惯用语
    voice_profile = Column(Text, nullable=True)  # 语音包描述

    # 关系
    relationships = Column(JSON, nullable=True)  # 与其他角色的关系

    # 状态追踪
    current_status = Column(JSON, nullable=True)  # 当前状态、位置、持有物等

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    project = relationship("Project", back_populates="characters")
    style_analysis = relationship("StyleAnalysis", back_populates="characters")


class LLMProvider(Base):
    """LLM提供商配置"""
    __tablename__ = "llm_providers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)  # OpenAI, Grok, AIHubMix, etc.
    base_url = Column(String(500), nullable=False)
    api_key = Column(String(500), nullable=False)

    is_active = Column(Boolean, default=True)
    is_default = Column(Boolean, default=False)

    # 性能追踪
    last_tested = Column(DateTime, nullable=True)
    avg_latency = Column(Float, nullable=True)
    success_rate = Column(Float, default=1.0)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Snapshot(Base):
    """项目快照 (版本控制)"""
    __tablename__ = "snapshots"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    label = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    # 完整项目状态
    project_state = Column(JSON, nullable=False)

    # 变更摘要
    changes_summary = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    project = relationship("Project", back_populates="snapshots")


class GenerationTask(Base):
    """生成任务记录"""
    __tablename__ = "generation_tasks"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    task_type = Column(String(50), nullable=False)  # outline, content, polish, etc.
    node_id = Column(Integer, ForeignKey("plot_nodes.id"), nullable=True)

    provider_id = Column(Integer, ForeignKey("llm_providers.id"), nullable=True)
    model = Column(String(100), nullable=False)

    # 请求与响应
    prompt_tokens = Column(Integer, nullable=True)
    completion_tokens = Column(Integer, nullable=True)
    total_tokens = Column(Integer, nullable=True)

    status = Column(String(20), default="pending")  # pending, running, completed, failed
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

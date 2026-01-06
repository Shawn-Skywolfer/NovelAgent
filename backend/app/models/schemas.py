"""
Pydantic Schemas for API Request/Response
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Any, Dict
from datetime import datetime
from enum import Enum


# ==================== 项目相关 ====================
class ProjectStatus(str, Enum):
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    genre: Optional[str] = None
    target_word_count: Optional[int] = None
    pov: str = "third_limited"


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[ProjectStatus] = None
    genre: Optional[str] = None
    target_word_count: Optional[int] = None
    pov: Optional[str] = None


class ProjectResponse(ProjectBase):
    id: int
    status: ProjectStatus
    current_word_count: int
    style_reference_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== 节点相关 ====================
class NodeStatus(str, Enum):
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SKIPPED = "skipped"


class NodeType(str, Enum):
    CHAPTER = "chapter"
    SCENE = "scene"
    BRANCH = "branch"
    ENDING = "ending"


class PlotNodeBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    summary: Optional[str] = None
    node_type: NodeType = NodeType.CHAPTER
    order: int = 0
    goals: Optional[List[str]] = None
    constraints: Optional[List[str]] = None
    word_count_target: Optional[int] = None


class PlotNodeCreate(PlotNodeBase):
    parent_id: Optional[int] = None
    project_id: int


class PlotNodeUpdate(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    content: Optional[str] = None
    status: Optional[NodeStatus] = None
    node_type: Optional[NodeType] = None
    order: Optional[int] = None
    goals: Optional[List[str]] = None
    constraints: Optional[List[str]] = None
    word_count_target: Optional[int] = None
    tension_level: Optional[float] = None
    is_branch_point: Optional[bool] = None
    branch_condition: Optional[str] = None


class PlotNodeResponse(PlotNodeBase):
    id: int
    project_id: int
    parent_id: Optional[int] = None
    status: NodeStatus
    content: Optional[str] = None
    word_count_actual: int
    tension_level: float
    is_branch_point: bool
    branch_condition: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PlotNodeTree(PlotNodeResponse):
    children: List["PlotNodeTree"] = []


# ==================== 灵感相关 ====================
class InspirationCreate(BaseModel):
    project_id: int
    title: str = Field(..., min_length=1, max_length=255)
    content: str
    category: Optional[str] = None
    tags: Optional[List[str]] = None


class InspirationUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    is_used: Optional[bool] = None


class InspirationResponse(BaseModel):
    id: int
    project_id: int
    title: str
    content: str
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    is_used: bool
    used_in_nodes: Optional[List[int]] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== 风格分析相关 ====================
class StyleAnalysisCreate(BaseModel):
    source_file: str
    source_type: str


class StyleAnalysisResponse(BaseModel):
    id: int
    source_file: str
    source_type: str
    sentence_length_avg: Optional[float] = None
    sentence_length_std: Optional[float] = None
    paragraph_length_avg: Optional[float] = None
    metaphor_usage: float
    dialogue_ratio: float
    description_ratio: float
    pacing_style: Optional[str] = None
    tense: str
    style_tags: Optional[Dict[str, Any]] = None
    writing_patterns: Optional[Dict[str, Any]] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== 角色相关 ====================
class CharacterCreate(BaseModel):
    project_id: int
    name: str = Field(..., min_length=1, max_length=100)
    role: Optional[str] = None
    appearance: Optional[str] = None
    personality: Optional[Dict[str, Any]] = None
    background: Optional[str] = None
    speech_pattern: Optional[Dict[str, Any]] = None
    voice_profile: Optional[str] = None
    relationships: Optional[Dict[str, Any]] = None


class CharacterUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    appearance: Optional[str] = None
    personality: Optional[Dict[str, Any]] = None
    background: Optional[str] = None
    speech_pattern: Optional[Dict[str, Any]] = None
    voice_profile: Optional[str] = None
    relationships: Optional[Dict[str, Any]] = None
    current_status: Optional[Dict[str, Any]] = None


class CharacterResponse(BaseModel):
    id: int
    project_id: int
    name: str
    role: Optional[str] = None
    appearance: Optional[str] = None
    personality: Optional[Dict[str, Any]] = None
    background: Optional[str] = None
    speech_pattern: Optional[Dict[str, Any]] = None
    voice_profile: Optional[str] = None
    relationships: Optional[Dict[str, Any]] = None
    current_status: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== Story Bible 相关 ====================
class StoryBibleCreate(BaseModel):
    project_id: int
    world_settings: Optional[Dict[str, Any]] = None
    magic_system: Optional[Dict[str, Any]] = None
    technology_level: Optional[str] = None
    geography: Optional[Dict[str, Any]] = None
    timeline: Optional[Dict[str, Any]] = None
    history_events: Optional[Dict[str, Any]] = None
    factions: Optional[Dict[str, Any]] = None
    rules_constraints: Optional[List[str]] = None


class StoryBibleUpdate(BaseModel):
    world_settings: Optional[Dict[str, Any]] = None
    magic_system: Optional[Dict[str, Any]] = None
    technology_level: Optional[str] = None
    geography: Optional[Dict[str, Any]] = None
    timeline: Optional[Dict[str, Any]] = None
    history_events: Optional[Dict[str, Any]] = None
    factions: Optional[Dict[str, Any]] = None
    rules_constraints: Optional[List[str]] = None


class StoryBibleResponse(BaseModel):
    id: int
    project_id: int
    world_settings: Optional[Dict[str, Any]] = None
    magic_system: Optional[Dict[str, Any]] = None
    technology_level: Optional[str] = None
    geography: Optional[Dict[str, Any]] = None
    timeline: Optional[Dict[str, Any]] = None
    history_events: Optional[Dict[str, Any]] = None
    factions: Optional[Dict[str, Any]] = None
    rules_constraints: Optional[List[str]] = None
    auto_extracted_settings: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== LLM 提供商相关 ====================
class LLMProviderCreate(BaseModel):
    name: str
    base_url: str
    api_key: str
    is_default: bool = False


class LLMProviderUpdate(BaseModel):
    name: Optional[str] = None
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None


class LLMProviderResponse(BaseModel):
    id: int
    name: str
    base_url: str
    api_key: str  # 实际应隐藏
    is_active: bool
    is_default: bool
    last_tested: Optional[datetime] = None
    avg_latency: Optional[float] = None
    success_rate: float
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LLMTestRequest(BaseModel):
    provider_id: int


class LLMTestResponse(BaseModel):
    success: bool
    latency_ms: Optional[float] = None
    error: Optional[str] = None


# ==================== 生成相关 ====================
class GenerateRequest(BaseModel):
    node_id: int
    provider_id: Optional[int] = None
    model: Optional[str] = None
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 2000
    force_refresh: bool = False


class GenerateResponse(BaseModel):
    task_id: int
    status: str
    content: Optional[str] = None


class PolishRequest(BaseModel):
    text: str
    mode: str = "show_dont_tell"  # show_dont_tell, descriptive, dialogue, etc.


class PolishResponse(BaseModel):
    original: str
    polished: str
    changes: List[str]


# ==================== 快照相关 ====================
class SnapshotCreate(BaseModel):
    project_id: int
    label: str
    description: Optional[str] = None


class SnapshotResponse(BaseModel):
    id: int
    project_id: int
    label: str
    description: Optional[str] = None
    project_state: Dict[str, Any]
    changes_summary: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================== 角色沙盒相关 ====================
class CharacterChatMessage(BaseModel):
    role: str  # user, assistant, system
    content: str


class CharacterChatRequest(BaseModel):
    character_id: int
    messages: List[CharacterChatMessage]
    temperature: float = 0.8


class CharacterChatResponse(BaseModel):
    response: str
    character_name: str


# ==================== 张力分析相关 ====================
class TensionAnalysisRequest(BaseModel):
    node_id: int


class TensionAnalysisResponse(BaseModel):
    node_id: int
    tension_level: float
    conflict_points: List[str]
    suggestions: List[str]

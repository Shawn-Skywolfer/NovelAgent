// 前端类型定义

export interface Project {
  id: number;
  name: string;
  description?: string;
  status: 'draft' | 'in_progress' | 'completed' | 'archived';
  genre?: string;
  target_word_count?: number;
  current_word_count: number;
  pov: string;
  style_reference_id?: number;
  created_at: string;
  updated_at: string;
}

export interface PlotNode {
  id: number;
  project_id: number;
  parent_id?: number;
  title: string;
  summary?: string;
  content?: string;
  node_type: 'chapter' | 'scene' | 'branch' | 'ending';
  status: 'planned' | 'in_progress' | 'completed' | 'skipped';
  order: number;
  goals?: string[];
  constraints?: string[];
  word_count_target?: number;
  word_count_actual: number;
  tension_level: number;
  is_branch_point: boolean;
  branch_condition?: string;
  created_at: string;
  updated_at: string;
  children?: PlotNode[];
}

export interface Inspiration {
  id: number;
  project_id: number;
  title: string;
  content: string;
  category?: string;
  tags?: string[];
  is_used: boolean;
  used_in_nodes?: number[];
  created_at: string;
}

export interface Character {
  id: number;
  project_id: number;
  name: string;
  role?: string;
  appearance?: string;
  personality?: Record<string, any>;
  background?: string;
  speech_pattern?: Record<string, any>;
  voice_profile?: string;
  relationships?: Record<string, any>;
  current_status?: Record<string, any>;
  created_at: string;
  updated_at: string;
}

export interface StoryBible {
  id: number;
  project_id: number;
  world_settings?: Record<string, any>;
  magic_system?: Record<string, any>;
  technology_level?: string;
  geography?: Record<string, any>;
  timeline?: Record<string, any>;
  history_events?: Record<string, any>;
  factions?: Record<string, any>;
  rules_constraints?: string[];
  auto_extracted_settings?: Record<string, any>;
  created_at: string;
  updated_at: string;
}

export interface StyleAnalysis {
  id: number;
  source_file: string;
  source_type: string;
  sentence_length_avg?: number;
  sentence_length_std?: number;
  paragraph_length_avg?: number;
  metaphor_usage: number;
  dialogue_ratio: number;
  description_ratio: number;
  pacing_style?: string;
  tense: string;
  style_tags?: string[];
  writing_patterns?: Record<string, any>;
  created_at: string;
}

export interface LLMProvider {
  id: number;
  name: string;
  base_url: string;
  api_key: string;
  is_active: boolean;
  is_default: boolean;
  last_tested?: string;
  avg_latency?: number;
  success_rate: number;
  created_at: string;
  updated_at: string;
}

export interface Snapshot {
  id: number;
  project_id: number;
  label: string;
  description?: string;
  project_state: Record<string, any>;
  changes_summary?: string;
  created_at: string;
}

// API 请求/响应类型
export interface CreateProjectRequest {
  name: string;
  description?: string;
  genre?: string;
  target_word_count?: number;
  pov?: string;
}

export interface UpdateProjectRequest {
  name?: string;
  description?: string;
  status?: Project['status'];
  genre?: string;
  target_word_count?: number;
  pov?: string;
}

export interface CreateNodeRequest {
  project_id: number;
  parent_id?: number;
  title: string;
  summary?: string;
  node_type?: PlotNode['node_type'];
  order?: number;
  goals?: string[];
  constraints?: string[];
  word_count_target?: number;
}

export interface GenerateRequest {
  node_id: number;
  provider_id?: number;
  model?: string;
  temperature?: number;
  max_tokens?: number;
  force_refresh?: boolean;
}

export interface GenerateResponse {
  task_id: number;
  status: string;
  content?: string;
}

export interface PolishRequest {
  text: string;
  mode?: 'show_dont_tell' | 'descriptive' | 'dialogue';
}

export interface PolishResponse {
  original: string;
  polished: string;
  changes: string[];
}

export interface CharacterChatRequest {
  character_id: number;
  messages: Array<{ role: string; content: string }>;
  temperature?: number;
}

export interface CharacterChatResponse {
  response: string;
  character_name: string;
}

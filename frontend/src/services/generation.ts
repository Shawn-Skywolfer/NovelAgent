// 生成 API 服务
import apiClient from './api';
import type { PolishRequest, PolishResponse } from '@/types';

export const generationApi = {
  // 润色文本
  polish: async (data: PolishRequest): Promise<PolishResponse> => {
    const response = await apiClient.post('/generation/polish', data);
    return response.data;
  },

  // 生成大纲
  generateOutline: async (projectId: number, prompt: string): Promise<any> => {
    const response = await apiClient.post('/generation/outline', null, {
      params: { project_id: projectId, prompt }
    });
    return response.data;
  },

  // 多视角重写
  rewritePerspective: async (
    text: string,
    perspective: 'first' | 'third_limited' | 'third_omniscient',
    projectId?: number
  ): Promise<any> => {
    const response = await apiClient.post('/generation/rewrite-perspective', null, {
      params: { perspective, project_id: projectId }
    });
    return response.data;
  },

  // 对话增强
  enhanceDialogue: async (
    text: string,
    characterName?: string,
    characterProfile?: string
  ): Promise<any> => {
    const response = await apiClient.post('/generation/dialogue-enhance', null, {
      params: { character_name: characterName, character_profile: characterProfile }
    });
    return response.data;
  },

  // 冲突建议
  getConflictSuggestions: async (nodeId: number): Promise<any> => {
    const response = await apiClient.post('/generation/conflict-suggestions', null, {
      params: { node_id: nodeId }
    });
    return response.data;
  },
};

// 角色 API 服务
import apiClient from './api';
import type { Character, CharacterChatRequest, CharacterChatResponse } from '@/types';

export const charactersApi = {
  // 获取角色列表
  list: async (projectId: number): Promise<Character[]> => {
    const response = await apiClient.get(`/characters/project/${projectId}`);
    return response.data;
  },

  // 获取角色详情
  get: async (id: number): Promise<Character> => {
    const response = await apiClient.get(`/characters/${id}`);
    return response.data;
  },

  // 创建角色
  create: async (data: Omit<Character, 'id' | 'created_at' | 'updated_at'>): Promise<Character> => {
    const response = await apiClient.post('/characters/', data);
    return response.data;
  },

  // 更新角色
  update: async (id: number, data: Partial<Character>): Promise<Character> => {
    const response = await apiClient.put(`/characters/${id}`, data);
    return response.data;
  },

  // 删除角色
  delete: async (id: number): Promise<void> => {
    await apiClient.delete(`/characters/${id}`);
  },

  // 角色聊天
  chat: async (data: CharacterChatRequest): Promise<CharacterChatResponse> => {
    const response = await apiClient.post(`/characters/${data.character_id}/chat`, data);
    return response.data;
  },

  // 保存语音包
  saveVoiceProfile: async (characterId: number, chatHistory: any[]): Promise<any> => {
    const response = await apiClient.post(`/characters/${characterId}/save-voice`, chatHistory);
    return response.data;
  },
};

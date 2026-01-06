// 灵感 API 服务
import apiClient from './api';
import type { Inspiration } from '@/types';

export const inspirationsApi = {
  // 获取灵感列表
  list: async (projectId: number, category?: string, isUsed?: boolean): Promise<Inspiration[]> => {
    const params: any = {};
    if (category) params.category = category;
    if (isUsed !== undefined) params.is_used = isUsed;
    const response = await apiClient.get(`/inspirations/project/${projectId}`, { params });
    return response.data;
  },

  // 获取灵感详情
  get: async (id: number): Promise<Inspiration> => {
    const response = await apiClient.get(`/inspirations/${id}`);
    return response.data;
  },

  // 创建灵感
  create: async (data: Omit<Inspiration, 'id' | 'created_at'>): Promise<Inspiration> => {
    const response = await apiClient.post('/inspirations/', data);
    return response.data;
  },

  // 更新灵感
  update: async (id: number, data: Partial<Inspiration>): Promise<Inspiration> => {
    const response = await apiClient.put(`/inspirations/${id}`, data);
    return response.data;
  },

  // 删除灵感
  delete: async (id: number): Promise<void> => {
    await apiClient.delete(`/inspirations/${id}`);
  },

  // 关联到节点
  attachToNode: async (inspirationId: number, nodeId: number): Promise<any> => {
    const response = await apiClient.post(`/inspirations/${inspirationId}/attach/${nodeId}`);
    return response.data;
  },
};

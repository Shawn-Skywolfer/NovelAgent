// 项目 API 服务
import apiClient from './api';
import type { Project, CreateProjectRequest, UpdateProjectRequest } from '@/types';

export const projectsApi = {
  // 获取项目列表
  list: async (skip = 0, limit = 100): Promise<Project[]> => {
    const response = await apiClient.get('/projects/', { params: { skip, limit } });
    return response.data;
  },

  // 获取项目详情
  get: async (projectId: number): Promise<Project> => {
    const response = await apiClient.get(`/projects/${projectId}`);
    return response.data;
  },

  // 创建项目
  create: async (data: CreateProjectRequest): Promise<Project> => {
    const response = await apiClient.post('/projects/', data);
    return response.data;
  },

  // 更新项目
  update: async (projectId: number, data: UpdateProjectRequest): Promise<Project> => {
    const response = await apiClient.put(`/projects/${projectId}`, data);
    return response.data;
  },

  // 删除项目
  delete: async (projectId: number): Promise<void> => {
    await apiClient.delete(`/projects/${projectId}`);
  },

  // 获取项目节点树
  getTree: async (projectId: number): Promise<any[]> => {
    const response = await apiClient.get(`/projects/${projectId}/tree`);
    return response.data;
  },
};

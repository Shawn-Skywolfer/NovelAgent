// 节点 API 服务
import apiClient from './api';
import type { PlotNode, CreateNodeRequest, GenerateRequest, GenerateResponse } from '@/types';

export const nodesApi = {
  // 获取节点列表
  list: async (projectId: number, parentId?: number): Promise<PlotNode[]> => {
    const params = parentId ? { parent_id: parentId } : {};
    const response = await apiClient.get(`/nodes/project/${projectId}`, { params });
    return response.data;
  },

  // 获取节点详情
  get: async (nodeId: number): Promise<PlotNode> => {
    const response = await apiClient.get(`/nodes/${nodeId}`);
    return response.data;
  },

  // 创建节点
  create: async (data: CreateNodeRequest): Promise<PlotNode> => {
    const response = await apiClient.post('/nodes/', data);
    return response.data;
  },

  // 更新节点
  update: async (nodeId: number, data: Partial<PlotNode>): Promise<PlotNode> => {
    const response = await apiClient.put(`/nodes/${nodeId}`, data);
    return response.data;
  },

  // 删除节点
  delete: async (nodeId: number): Promise<void> => {
    await apiClient.delete(`/nodes/${nodeId}`);
  },

  // 生成内容
  generate: async (data: GenerateRequest): Promise<GenerateResponse> => {
    const response = await apiClient.post(`/nodes/${data.node_id}/generate`, data);
    return response.data;
  },

  // 分析张力
  analyzeTension: async (nodeId: number): Promise<any> => {
    const response = await apiClient.post(`/nodes/${nodeId}/analyze-tension`);
    return response.data;
  },
};

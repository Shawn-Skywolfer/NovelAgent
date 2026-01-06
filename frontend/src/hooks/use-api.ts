// React Query Hooks
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { projectsApi } from '@/services/projects';
import { nodesApi } from '@/services/nodes';
import { inspirationsApi } from '@/services/inspirations';
import { charactersApi } from '@/services/characters';
import { generationApi } from '@/services/generation';
import type { CreateProjectRequest, UpdateProjectRequest, CreateNodeRequest } from '@/types';

// ============ Projects ============
export function useProjects() {
  return useQuery({
    queryKey: ['projects'],
    queryFn: () => projectsApi.list(),
  });
}

export function useProject(projectId: number) {
  return useQuery({
    queryKey: ['project', projectId],
    queryFn: () => projectsApi.get(projectId),
    enabled: !!projectId,
  });
}

export function useProjectTree(projectId: number) {
  return useQuery({
    queryKey: ['project-tree', projectId],
    queryFn: () => projectsApi.getTree(projectId),
    enabled: !!projectId,
  });
}

export function useCreateProject() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreateProjectRequest) => projectsApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['projects'] });
    },
  });
}

export function useUpdateProject() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ projectId, data }: { projectId: number; data: UpdateProjectRequest }) =>
      projectsApi.update(projectId, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['project', variables.projectId] });
      queryClient.invalidateQueries({ queryKey: ['projects'] });
    },
  });
}

export function useDeleteProject() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (projectId: number) => projectsApi.delete(projectId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['projects'] });
    },
  });
}

// ============ Nodes ============
export function useNodes(projectId: number, parentId?: number) {
  return useQuery({
    queryKey: ['nodes', projectId, parentId],
    queryFn: () => nodesApi.list(projectId, parentId),
    enabled: !!projectId,
  });
}

export function useNode(nodeId: number) {
  return useQuery({
    queryKey: ['node', nodeId],
    queryFn: () => nodesApi.get(nodeId),
    enabled: !!nodeId,
  });
}

export function useCreateNode() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreateNodeRequest) => nodesApi.create(data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['nodes', variables.project_id] });
      queryClient.invalidateQueries({ queryKey: ['project-tree', variables.project_id] });
    },
  });
}

export function useUpdateNode() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ nodeId, data }: { nodeId: number; data: any }) =>
      nodesApi.update(nodeId, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['node', variables.nodeId] });
      queryClient.invalidateQueries({ queryKey: ['nodes'] });
    },
  });
}

export function useDeleteNode() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (nodeId: number) => nodesApi.delete(nodeId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['nodes'] });
      queryClient.invalidateQueries({ queryKey: ['project-tree'] });
    },
  });
}

export function useGenerateContent() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: any) => nodesApi.generate(data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['node', variables.node_id] });
    },
  });
}

// ============ Inspirations ============
export function useInspirations(projectId: number) {
  return useQuery({
    queryKey: ['inspirations', projectId],
    queryFn: () => inspirationsApi.list(projectId),
    enabled: !!projectId,
  });
}

export function useCreateInspiration() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: any) => inspirationsApi.create(data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['inspirations', variables.project_id] });
    },
  });
}

export function useUpdateInspiration() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: any }) =>
      inspirationsApi.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['inspirations'] });
    },
  });
}

export function useDeleteInspiration() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: number) => inspirationsApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['inspirations'] });
    },
  });
}

// ============ Characters ============
export function useCharacters(projectId: number) {
  return useQuery({
    queryKey: ['characters', projectId],
    queryFn: () => charactersApi.list(projectId),
    enabled: !!projectId,
  });
}

export function useCharacter(characterId: number) {
  return useQuery({
    queryKey: ['character', characterId],
    queryFn: () => charactersApi.get(characterId),
    enabled: !!characterId,
  });
}

export function useCreateCharacter() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: any) => charactersApi.create(data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['characters', variables.project_id] });
    },
  });
}

export function useUpdateCharacter() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: any }) =>
      charactersApi.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['characters'] });
      queryClient.invalidateQueries({ queryKey: ['character'] });
    },
  });
}

export function useDeleteCharacter() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: number) => charactersApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['characters'] });
    },
  });
}

export function useCharacterChat() {
  return useMutation({
    mutationFn: (data: any) => charactersApi.chat(data),
  });
}

// ============ Generation ============
export function usePolishText() {
  return useMutation({
    mutationFn: (data: any) => generationApi.polish(data),
  });
}

export function useGenerateOutline() {
  return useMutation({
    mutationFn: ({ projectId, prompt }: { projectId: number; prompt: string }) =>
      generationApi.generateOutline(projectId, prompt),
  });
}

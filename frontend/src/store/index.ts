// 全局状态管理 - Zustand Store
import { create } from 'zustand';
import { devtools, persist } from 'zustand/middleware';
import type { Project, PlotNode, Character, Inspiration } from '@/types';

interface AppState {
  // 当前项目
  currentProject: Project | null;
  setCurrentProject: (project: Project | null) => void;

  // 当前节点
  currentNode: PlotNode | null;
  setCurrentNode: (node: PlotNode | null) => void;

  // UI 状态
  sidebarOpen: boolean;
  setSidebarOpen: (open: boolean) => void;

  inspirationDrawerOpen: boolean;
  setInspirationDrawerOpen: (open: boolean) => void;

  // 选中的灵感
  selectedInspirations: number[];
  setSelectedInspirations: (ids: number[]) => void;

  // 主题
  theme: 'light' | 'dark';
  setTheme: (theme: 'light' | 'dark') => void;

  // 加载状态
  isLoading: boolean;
  setIsLoading: (loading: boolean) => void;
}

export const useAppStore = create<AppState>()(
  devtools(
    persist(
      (set) => ({
        // 初始状态
        currentProject: null,
        currentNode: null,
        sidebarOpen: true,
        inspirationDrawerOpen: false,
        selectedInspirations: [],
        theme: 'light',
        isLoading: false,

        // Actions
        setCurrentProject: (project) => set({ currentProject: project }),
        setCurrentNode: (node) => set({ currentNode: node }),
        setSidebarOpen: (open) => set({ sidebarOpen: open }),
        setInspirationDrawerOpen: (open) => set({ inspirationDrawerOpen: open }),
        setSelectedInspirations: (ids) => set({ selectedInspirations: ids }),
        setTheme: (theme) => set({ theme }),
        setIsLoading: (loading) => set({ isLoading: loading }),
      }),
      {
        name: 'novelagent-storage',
        partialize: (state) => ({
          theme: state.theme,
          sidebarOpen: state.sidebarOpen,
        }),
      }
    )
  )
);

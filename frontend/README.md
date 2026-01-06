# NovelAgent Frontend

智能小说创作助手的前端应用，基于 Electron + React + TypeScript + Vite 构建。

## 开发

```bash
# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 启动 Electron 开发模式
npm run electron:dev

# 构建生产版本
npm run build

# 构建 Electron 应用
npm run electron:build
```

## 项目结构

```
src/
├── components/     # React 组件
│   ├── Editor.tsx              # Markdown 编辑器
│   ├── NodeTree.tsx            # 章节树
│   └── InspirationDrawer.tsx   # 灵感抽屉
├── pages/         # 页面组件
│   ├── ProjectsPage.tsx        # 项目列表
│   ├── ProjectPage.tsx         # 项目详情
│   └── EditorPage.tsx          # 编辑器页面
├── services/      # API 服务
│   ├── api.ts                  # Axios 客户端
│   ├── projects.ts             # 项目 API
│   ├── nodes.ts                # 节点 API
│   ├── inspirations.ts         # 灵感 API
│   ├── characters.ts           # 角色 API
│   └── generation.ts           # 生成 API
├── store/         # 状态管理
│   └── index.ts                # Zustand store
├── hooks/         # React Hooks
│   └── use-api.ts              # React Query hooks
├── types/         # TypeScript 类型
│   └── index.ts
├── utils/         # 工具函数
│   └── index.ts
├── App.tsx        # 主应用组件
├── main.tsx       # 应用入口
└── index.css      # 全局样式
```

## 技术栈

- **Electron** - 桌面应用框架
- **React 18** - UI 框架
- **TypeScript** - 类型安全
- **Vite** - 构建工具
- **React Router** - 路由
- **Tailwind CSS** - 样式
- **Zustand** - 状态管理
- **React Query** - 数据获取和缓存
- **Axios** - HTTP 客户端

## 配置

### Vite 配置

Vite 配置了代理将 `/api` 请求转发到后端服务（`http://127.0.0.1:8000`）。

### Electron 配置

开发模式下，Electron 会加载 Vite 开发服务器。生产模式下，会加载构建后的静态文件。

## 组件说明

### Editor

Markdown 编辑器组件，支持：
- 自动高度调整
- Tab 键输入
- 只读模式

### NodeTree

章节树组件，支持：
- 展开/折叠子节点
- 选择节点
- 显示节点状态和类型

### InspirationDrawer

灵感抽屉组件，支持：
- 创建新灵感
- 查看灵感列表
- 灵感分类和标签

## 状态管理

使用 Zustand 进行全局状态管理：

```typescript
const { currentProject, setCurrentProject } = useAppStore();
```

主要状态：
- `currentProject` - 当前项目
- `currentNode` - 当前节点
- `sidebarOpen` - 侧边栏开关
- `inspirationDrawerOpen` - 灵感抽屉开关
- `theme` - 主题

## 数据获取

使用 React Query 进行数据获取和缓存：

```typescript
const { data: projects, isLoading } = useProjects();
const createProject = useCreateProject();
```

## 路由

- `/` - 重定向到项目列表
- `/projects` - 项目列表页面
- `/projects/:projectId` - 项目详情页面
- `/editor/:projectId` - 编辑器页面
- `/editor/:projectId/:nodeId` - 编辑特定节点

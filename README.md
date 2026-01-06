# NovelAgent - 智能小说创作助手

> 深度融合大语言模型的小说创作工具，具备"作家思维"的辅助创作系统

## 功能特性

### 核心功能

- **风格模仿引擎** - 上传参考小说，AI 学习并模仿其写作风格
- **节点式大纲系统** - 可视化故事树，支持分支剧情和情节管理
- **灵感管理** - 随时记录灵感，拖拽注入到章节生成
- **动态世界观设定集** - 自动从生成内容中提取新设定
- **多 LLM 支持** - 支持 OpenAI 格式的 API（Grok、AIHubMix 等）
- **版本控制** - 每次修改自动快照，随时回滚

### 作家增强功能

- **Show, Don't Tell 润色** - 自动将叙述转化为动作和感官描写
- **角色沙盒** - 与角色对话测试其语气，保存为语音包
- **张力分析器** - 分析章节张力，获得改进建议
- **多视角重写** - 一键生成不同人称视角的版本

## 技术架构

```
NovelAgent/
├── backend/          # Python FastAPI 后端
│   ├── app/
│   │   ├── api/      # API 端点
│   │   ├── core/     # 核心配置
│   │   ├── models/   # 数据模型
│   │   └── services/ # 业务逻辑
│   └── main.py
├── frontend/         # Electron + React 前端
│   ├── electron/    # Electron 主进程
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── services/
│       └── store/
└── shared/           # 共享类型和工具
```

### 技术栈

**后端**
- FastAPI - 异步 Web 框架
- SQLAlchemy - ORM
- SQLite - 本地数据库
- ChromaDB - 向量数据库（RAG）
- LangChain - LLM 集成
- OpenAI API - 模型接口

**前端**
- Electron - 桌面应用框架
- React - UI 框架
- TypeScript - 类型安全
- Vite - 构建工具
- Tailwind CSS - 样式
- Zustand - 状态管理
- React Query - 数据获取

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- OpenAI API Key（或其他兼容的 API）

### 后端设置

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的 API Key

# 启动后端
python main.py
```

后端将运行在 `http://127.0.0.1:8000`

API 文档：`http://127.0.0.1:8000/docs`

### 前端设置

```bash
cd frontend

# 安装依赖
npm install

# 开发模式
npm run dev

# 构建 Electron 应用
npm run electron:build
```

前端开发服务器：`http://localhost:5173`

## 使用指南

### 1. 创建项目

点击"新建项目"，输入项目名称和基本设定。

### 2. 上传风格参考

在"项目设置"中上传你想模仿风格的参考小说（支持 txt、docx、pdf、epub）。

### 3. 创建章节大纲

使用大纲管理工具创建章节节点，可以设定：
- 章节标题和概要
- 本章目标
- 约束条件
- 分支剧情

### 4. 生成内容

选择一个章节节点，点击"AI 生成"按钮。AI 会根据：
- 前续章节的上下文
- 世界观设定集
- 风格参考
- 关联的灵感

生成符合逻辑和风格的章节内容。

### 5. 润色和修改

使用"Show, Don't Tell"润色功能增强描写，或手动编辑内容。

### 6. 版本管理

系统会自动为每次生成创建快照，可以随时回滚到之前的状态。

## API 文档

启动后端服务后，访问 `http://127.0.0.1:8000/docs` 查看完整的 API 文档。

### 主要端点

- `GET /api/v1/projects/` - 获取项目列表
- `POST /api/v1/projects/` - 创建项目
- `GET /api/v1/nodes/project/{project_id}` - 获取项目节点
- `POST /api/v1/nodes/{node_id}/generate` - 生成节点内容
- `POST /api/v1/generation/polish` - 润色文本
- `POST /api/v1/characters/{character_id}/chat` - 角色聊天

## 配置说明

### 后端配置 (.env)

```env
# API 配置
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
DEFAULT_MODEL=gpt-4o-mini
DEFAULT_TEMPERATURE=0.7

# 数据库
DATABASE_URL=sqlite+aiosqlite:///./data/db/novelagent.db

# 向量数据库
CHROMA_PERSIST_DIR=./data/vectors
```

### 前端配置

前端通过 Vite 代理将 `/api` 请求转发到后端服务。

## 开发计划

- [ ] 本地 LLM 支持（Ollama）
- [ ] 语音转文字灵感录入
- [ ] 导出为 PDF/EPUB
- [ ] 协作编辑功能
- [ ] 云端同步

## 贡献指南

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

---

**NovelAgent** - 让 AI 成为你的创作助手

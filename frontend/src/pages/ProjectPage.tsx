// 项目详情页面
import { useParams, useNavigate } from 'react-router-dom';
import { useProject, useProjectTree } from '@/hooks/use-api';
import { ArrowLeft, Settings, BookOpen, Users, Lightbulb, GitBranch, Edit } from 'lucide-react';

export default function ProjectPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const navigate = useNavigate();
  const { data: project, isLoading } = useProject(Number(projectId));
  const { data: tree } = useProjectTree(Number(projectId));

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  if (!project) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <h2 className="text-xl font-semibold mb-2">项目不存在</h2>
          <button
            onClick={() => navigate('/projects')}
            className="text-primary hover:underline"
          >
            返回项目列表
          </button>
        </div>
      </div>
    );
  }

  const stats = [
    { label: '字数', value: project.current_word_count.toLocaleString() + ' 字' },
    { label: '状态', value: project.status === 'draft' ? '草稿' : '进行中' },
    { label: '视角', value: project.pov === 'first' ? '第一人称' : '第三人称' },
  ];

  const tools = [
    { icon: Edit, label: '编辑器', href: `/editor/${projectId}` },
    { icon: GitBranch, label: '大纲管理', href: `/projects/${projectId}/outline` },
    { icon: Users, label: '角色管理', href: `/projects/${projectId}/characters` },
    { icon: Lightbulb, label: '灵感库', href: `/projects/${projectId}/inspirations` },
    { icon: BookOpen, label: '设定集', href: `/projects/${projectId}/bible` },
    { icon: Settings, label: '项目设置', href: `/projects/${projectId}/settings` },
  ];

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b bg-card">
        <div className="container mx-auto px-6 py-4">
          <button
            onClick={() => navigate('/projects')}
            className="flex items-center gap-2 text-muted-foreground hover:text-foreground transition mb-4"
          >
            <ArrowLeft className="w-4 h-4" />
            返回
          </button>

          <div className="flex items-start justify-between">
            <div>
              <h1 className="text-3xl font-bold mb-2">{project.name}</h1>
              <p className="text-muted-foreground">
                {project.description || '暂无描述'}
              </p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-6 py-8">
        {/* Stats */}
        <div className="grid grid-cols-3 gap-4 mb-8">
          {stats.map((stat) => (
            <div key={stat.label} className="p-4 bg-card border border-border rounded-lg">
              <div className="text-sm text-muted-foreground mb-1">{stat.label}</div>
              <div className="text-xl font-semibold">{stat.value}</div>
            </div>
          ))}
        </div>

        {/* Tools */}
        <h2 className="text-xl font-semibold mb-4">创作工具</h2>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mb-8">
          {tools.map((tool) => (
            <button
              key={tool.label}
              onClick={() => navigate(tool.href)}
              className="flex flex-col items-center gap-3 p-6 bg-card border border-border rounded-lg hover:shadow-md hover:border-primary/50 transition"
            >
              <tool.icon className="w-8 h-8 text-primary" />
              <span className="font-medium">{tool.label}</span>
            </button>
          ))}
        </div>

        {/* Recent Activity */}
        <h2 className="text-xl font-semibold mb-4">最近活动</h2>
        <div className="p-6 bg-card border border-border rounded-lg text-center text-muted-foreground">
          暂无活动记录
        </div>
      </main>
    </div>
  );
}

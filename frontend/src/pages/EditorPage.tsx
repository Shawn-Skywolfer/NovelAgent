// 编辑器页面
import { useParams, useNavigate } from 'react-router-dom';
import { useState, useEffect } from 'react';
import { useProject, useNode, useNodes, useGenerateContent } from '@/hooks/use-api';
import { useAppStore } from '@/store';
import {
  ArrowLeft,
  Save,
  Sparkles,
  Sidebar,
  Lightbulb,
  ChevronRight,
  ChevronDown,
} from 'lucide-react';
import Editor from '@/components/Editor';
import NodeTree from '@/components/NodeTree';
import InspirationDrawer from '@/components/InspirationDrawer';

export default function EditorPage() {
  const { projectId, nodeId } = useParams<{ projectId: string; nodeId: string }>();
  const navigate = useNavigate();
  const { data: project } = useProject(Number(projectId));
  const { data: currentNode } = useNode(Number(nodeId || 0));
  const { data: nodes } = useNodes(Number(projectId));
  const generateContent = useGenerateContent();

  const { sidebarOpen, setSidebarOpen, inspirationDrawerOpen, setInspirationDrawerOpen, setCurrentNode } = useAppStore();

  const [content, setContent] = useState('');
  const [selectedNodeId, setSelectedNodeId] = useState<number | null>(null);
  const [expandedNodes, setExpandedNodes] = useState<Set<number>>(new Set());

  // 设置当前节点
  useEffect(() => {
    if (currentNode) {
      setContent(currentNode.content || '');
      setCurrentNode(currentNode);
      setSelectedNodeId(currentNode.id);
    }
  }, [currentNode, setCurrentNode]);

  // 如果没有选中节点，选择第一个
  useEffect(() => {
    if (!nodeId && nodes && nodes.length > 0) {
      navigate(`/editor/${projectId}/${nodes[0].id}`, { replace: true });
    }
  }, [nodeId, nodes, projectId, navigate]);

  const handleNodeSelect = (nodeId: number) => {
    navigate(`/editor/${projectId}/${nodeId}`);
  };

  const handleGenerate = async () => {
    if (!selectedNodeId) return;

    try {
      const result = await generateContent.mutateAsync({
        node_id: selectedNodeId,
        temperature: 0.7,
        max_tokens: 2000,
      });

      if (result.content) {
        setContent(result.content);
      }
    } catch (error) {
      console.error('Failed to generate content:', error);
    }
  };

  const handleSave = async () => {
    // TODO: 实现保存功能
    console.log('Saving content...');
  };

  if (!project) {
    return <div>Loading...</div>;
  }

  return (
    <div className="flex h-screen bg-background">
      {/* Left Sidebar - Node Tree */}
      {sidebarOpen && (
        <div className="w-64 border-r border-border bg-card flex flex-col">
          <div className="p-4 border-b border-border flex items-center justify-between">
            <h2 className="font-semibold">章节大纲</h2>
            <button
              onClick={() => setSidebarOpen(false)}
              className="p-1 hover:bg-secondary rounded"
            >
              <Sidebar className="w-4 h-4" />
            </button>
          </div>
          <div className="flex-1 overflow-y-auto p-4">
            <NodeTree
              nodes={nodes || []}
              selectedNodeId={selectedNodeId}
              expandedNodes={expandedNodes}
              onNodeSelect={handleNodeSelect}
              onToggleExpand={(id) => {
                const newExpanded = new Set(expandedNodes);
                if (newExpanded.has(id)) {
                  newExpanded.delete(id);
                } else {
                  newExpanded.add(id);
                }
                setExpandedNodes(newExpanded);
              }}
            />
          </div>
        </div>
      )}

      {/* Main Editor Area */}
      <div className="flex-1 flex flex-col">
        {/* Editor Header */}
        <div className="h-14 border-b border-border bg-card flex items-center justify-between px-4">
          <div className="flex items-center gap-3">
            {!sidebarOpen && (
              <button
                onClick={() => setSidebarOpen(true)}
                className="p-2 hover:bg-secondary rounded"
              >
                <Sidebar className="w-4 h-4" />
              </button>
            )}
            <button
              onClick={() => navigate(`/projects/${projectId}`)}
              className="p-2 hover:bg-secondary rounded"
            >
              <ArrowLeft className="w-4 h-4" />
            </button>
            <div>
              <h1 className="font-semibold">{currentNode?.title || '未选择章节'}</h1>
              <p className="text-xs text-muted-foreground">
                {currentNode?.summary || '暂无概要'}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => setInspirationDrawerOpen(!inspirationDrawerOpen)}
              className="flex items-center gap-2 px-3 py-1.5 text-sm border border-input rounded-lg hover:bg-secondary transition"
            >
              <Lightbulb className="w-4 h-4" />
              灵感
            </button>
            <button
              onClick={handleGenerate}
              disabled={generateContent.isPending || !selectedNodeId}
              className="flex items-center gap-2 px-3 py-1.5 text-sm bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 transition disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <Sparkles className="w-4 h-4" />
              {generateContent.isPending ? '生成中...' : 'AI 生成'}
            </button>
            <button
              onClick={handleSave}
              className="flex items-center gap-2 px-3 py-1.5 text-sm border border-input rounded-lg hover:bg-secondary transition"
            >
              <Save className="w-4 h-4" />
              保存
            </button>
          </div>
        </div>

        {/* Editor Content */}
        <div className="flex-1 overflow-y-auto">
          <Editor
            value={content}
            onChange={setContent}
            placeholder="开始写作..."
          />
        </div>
      </div>

      {/* Right Drawer - Inspirations */}
      {inspirationDrawerOpen && (
        <InspirationDrawer
          projectId={Number(projectId)}
          onClose={() => setInspirationDrawerOpen(false)}
        />
      )}
    </div>
  );
}

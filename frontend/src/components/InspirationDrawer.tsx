// 灵感抽屉组件
import { useState } from 'react';
import { useInspirations, useCreateInspiration } from '@/hooks/use-api';
import { X, Plus, Lightbulb, Tag } from 'lucide-react';
import type { Inspiration } from '@/types';

interface InspirationDrawerProps {
  projectId: number;
  onClose: () => void;
}

export default function InspirationDrawer({ projectId, onClose }: InspirationDrawerProps) {
  const { data: inspirations, isLoading } = useInspirations(projectId);
  const createInspiration = useCreateInspiration();

  const [showNewForm, setShowNewForm] = useState(false);
  const [newInspiration, setNewInspiration] = useState({
    title: '',
    content: '',
    category: '',
  });

  const handleCreate = async () => {
    if (!newInspiration.title.trim() || !newInspiration.content.trim()) return;

    try {
      await createInspiration.mutateAsync({
        project_id: projectId,
        ...newInspiration,
        is_used: false,
      });
      setNewInspiration({ title: '', content: '', category: '' });
      setShowNewForm(false);
    } catch (error) {
      console.error('Failed to create inspiration:', error);
    }
  };

  return (
    <div className="w-80 border-l border-border bg-card flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-border flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Lightbulb className="w-5 h-5 text-primary" />
          <h2 className="font-semibold">灵感库</h2>
        </div>
        <button
          onClick={onClose}
          className="p-1 hover:bg-secondary rounded"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      {/* New Inspiration Button */}
      <div className="p-4 border-b border-border">
        {!showNewForm ? (
          <button
            onClick={() => setShowNewForm(true)}
            className="w-full flex items-center justify-center gap-2 py-2 border border-dashed border-input rounded-lg hover:border-primary hover:bg-secondary/50 transition"
          >
            <Plus className="w-4 h-4" />
            添加灵感
          </button>
        ) : (
          <div className="space-y-3">
            <input
              type="text"
              value={newInspiration.title}
              onChange={(e) => setNewInspiration({ ...newInspiration, title: e.target.value })}
              placeholder="灵感标题..."
              className="w-full px-3 py-2 text-sm bg-background border border-input rounded-lg focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <textarea
              value={newInspiration.content}
              onChange={(e) => setNewInspiration({ ...newInspiration, content: e.target.value })}
              placeholder="详细描述..."
              rows={3}
              className="w-full px-3 py-2 text-sm bg-background border border-input rounded-lg focus:outline-none focus:ring-2 focus:ring-ring resize-none"
            />
            <input
              type="text"
              value={newInspiration.category}
              onChange={(e) => setNewInspiration({ ...newInspiration, category: e.target.value })}
              placeholder="分类（可选）..."
              className="w-full px-3 py-2 text-sm bg-background border border-input rounded-lg focus:outline-none focus:ring-2 focus:ring-ring"
            />
            <div className="flex gap-2">
              <button
                onClick={handleCreate}
                disabled={!newInspiration.title.trim() || !newInspiration.content.trim()}
                className="flex-1 py-2 text-sm bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 transition disabled:opacity-50 disabled:cursor-not-allowed"
              >
                保存
              </button>
              <button
                onClick={() => {
                  setShowNewForm(false);
                  setNewInspiration({ title: '', content: '', category: '' });
                }}
                className="px-4 py-2 text-sm border border-input rounded-lg hover:bg-secondary transition"
              >
                取消
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Inspirations List */}
      <div className="flex-1 overflow-y-auto p-4">
        {isLoading ? (
          <div className="text-center text-muted-foreground py-8">
            加载中...
          </div>
        ) : inspirations && inspirations.length > 0 ? (
          <div className="space-y-3">
            {inspirations.map((inspiration: Inspiration) => (
              <div
                key={inspiration.id}
                className="p-3 bg-secondary/50 rounded-lg hover:bg-secondary transition cursor-pointer"
              >
                <div className="flex items-start justify-between mb-2">
                  <h3 className="font-medium text-sm">{inspiration.title}</h3>
                  {inspiration.category && (
                    <span className="text-xs px-2 py-0.5 bg-primary/10 text-primary rounded">
                      {inspiration.category}
                    </span>
                  )}
                </div>
                <p className="text-xs text-muted-foreground line-clamp-3">
                  {inspiration.content}
                </p>
                {inspiration.tags && inspiration.tags.length > 0 && (
                  <div className="flex items-center gap-1 mt-2">
                    <Tag className="w-3 h-3 text-muted-foreground" />
                    <div className="flex gap-1 flex-wrap">
                      {inspiration.tags.map((tag) => (
                        <span
                          key={tag}
                          className="text-xs px-1.5 py-0.5 bg-background rounded"
                        >
                          {tag}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center text-muted-foreground py-8">
            <Lightbulb className="w-12 h-12 mx-auto mb-2 opacity-50" />
            <p className="text-sm">还没有灵感</p>
            <p className="text-xs">记录你的创作灵感吧</p>
          </div>
        )}
      </div>
    </div>
  );
}

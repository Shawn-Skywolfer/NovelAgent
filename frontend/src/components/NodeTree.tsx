// 节点树组件
import { getNodeTypeColor, getNodeStatusColor } from '@/utils';
import { ChevronRight, ChevronDown, FileText } from 'lucide-react';
import type { PlotNode } from '@/types';

interface NodeTreeProps {
  nodes: PlotNode[];
  selectedNodeId: number | null;
  expandedNodes: Set<number>;
  onNodeSelect: (nodeId: number) => void;
  onToggleExpand: (nodeId: number) => void;
}

export default function NodeTree({
  nodes,
  selectedNodeId,
  expandedNodes,
  onNodeSelect,
  onToggleExpand,
}: NodeTreeProps) {
  const buildTree = (parentId: number | null = null): PlotNode[] => {
    return nodes
      .filter((node) => node.parent_id === parentId)
      .sort((a, b) => a.order - b.order);
  };

  const renderNode = (node: PlotNode, level: number = 0) => {
    const hasChildren = nodes.some((n) => n.parent_id === node.id);
    const isExpanded = expandedNodes.has(node.id);
    const isSelected = selectedNodeId === node.id;

    return (
      <div key={node.id}>
        <div
          className={`flex items-center gap-2 py-2 px-2 rounded cursor-pointer hover:bg-secondary transition ${
            isSelected ? 'bg-secondary' : ''
          }`}
          style={{ paddingLeft: `${level * 16 + 8}px` }}
          onClick={() => onNodeSelect(node.id)}
        >
          {/* Expand/Collapse Button */}
          {hasChildren ? (
            <button
              onClick={(e) => {
                e.stopPropagation();
                onToggleExpand(node.id);
              }}
              className="p-0.5 hover:bg-background rounded"
            >
              {isExpanded ? (
                <ChevronDown className="w-3 h-3" />
              ) : (
                <ChevronRight className="w-3 h-3" />
              )}
            </button>
          ) : (
            <div className="w-4" />
          )}

          {/* Status Indicator */}
          <div
            className={`w-2 h-2 rounded-full ${getNodeStatusColor(node.status)}`}
          />

          {/* Type Indicator */}
          <div className={`w-2 h-2 rounded ${getNodeTypeColor(node.node_type)}`} />

          {/* Title */}
          <span className="flex-1 text-sm truncate">{node.title}</span>

          {/* Word Count */}
          {node.word_count_actual > 0 && (
            <span className="text-xs text-muted-foreground">
              {node.word_count_actual.toLocaleString()}
            </span>
          )}
        </div>

        {/* Children */}
        {hasChildren && isExpanded && (
          <div>
            {buildTree(node.id).map((child) => renderNode(child, level + 1))}
          </div>
        )}
      </div>
    );
  };

  const topLevelNodes = buildTree();

  if (topLevelNodes.length === 0) {
    return (
      <div className="text-center text-muted-foreground py-8">
        <FileText className="w-12 h-12 mx-auto mb-2 opacity-50" />
        <p className="text-sm">暂无章节</p>
        <p className="text-xs">点击上方按钮创建新章节</p>
      </div>
    );
  }

  return (
    <div>
      {topLevelNodes.map((node) => renderNode(node))}
    </div>
  );
}

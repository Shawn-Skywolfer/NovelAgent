// 项目设置页面
import { useParams, useNavigate } from 'react-router-dom';
import { useState, useEffect } from 'react';
import { useProject } from '@/hooks/use-api';
import { ArrowLeft, Save, Server, Key, Search, RefreshCw, ChevronDown, CheckCircle, XCircle, Loader2 } from 'lucide-react';
import axios from 'axios';

interface Model {
  id: string;
  name: string;
  provider: string;
  context: number;
}

interface HealthStatus {
  success: boolean;
  latency_ms?: number;
  error?: string;
}

export default function ProjectSettingsPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const navigate = useNavigate();
  const { data: project, isLoading } = useProject(Number(projectId));

  const [llmName, setLlmName] = useState('OpenAI');
  const [llmBaseUrl, setLlmBaseUrl] = useState('https://api.openai.com/v1');
  const [llmApiKey, setLlmApiKey] = useState('');
  const [selectedModel, setSelectedModel] = useState('gpt-4o-mini');

  const [models, setModels] = useState<Model[]>([]);
  const [filteredModels, setFilteredModels] = useState<Model[]>([]);
  const [searchKeyword, setSearchKeyword] = useState('');
  const [isLoadingModels, setIsLoadingModels] = useState(false);
  const [showModelDropdown, setShowModelDropdown] = useState(false);

  const [healthStatus, setHealthStatus] = useState<HealthStatus | null>(null);
  const [isTestingHealth, setIsTestingHealth] = useState(false);
  const [savedProviderId, setSavedProviderId] = useState<number | null>(null);

  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');

  // 加载常见模型列表
  useEffect(() => {
    loadCommonModels();
    // 加载已保存的提供商配置
    loadSavedProvider();
  }, []);

  // 搜索过滤模型
  useEffect(() => {
    if (searchKeyword) {
      const filtered = models.filter(m =>
        m.id.toLowerCase().includes(searchKeyword.toLowerCase()) ||
        m.name.toLowerCase().includes(searchKeyword.toLowerCase()) ||
        m.provider.toLowerCase().includes(searchKeyword.toLowerCase())
      );
      setFilteredModels(filtered);
    } else {
      setFilteredModels(models);
    }
  }, [searchKeyword, models]);

  const loadCommonModels = async () => {
    setIsLoadingModels(true);
    try {
      const response = await axios.get('/api/v1/models/common');
      setModels(response.data.models);
      setFilteredModels(response.data.models);
    } catch (error) {
      console.error('Failed to load models:', error);
    }
    setIsLoadingModels(false);
  };

  const loadSavedProvider = async () => {
    try {
      const response = await axios.get('/api/v1/llm-providers/default/get');
      if (response.data) {
        setSavedProviderId(response.data.id);
        setLlmName(response.data.name);
        setLlmBaseUrl(response.data.base_url);
      }
    } catch (error) {
      // 没有保存的提供商
    }
  };

  const testConnection = async () => {
    if (!llmApiKey) {
      setMessage('请先输入 API Key');
      setTimeout(() => setMessage(''), 3000);
      return;
    }

    setIsTestingHealth(true);
    setHealthStatus(null);

    try {
      // 如果有已保存的提供商，使用它；否则创建临时测试
      let providerId = savedProviderId;

      if (!providerId) {
        // 先保存配置
        const saveResponse = await axios.post('/api/v1/llm-providers/', {
          name: llmName,
          base_url: llmBaseUrl,
          api_key: llmApiKey,
          is_default: false,
        });
        providerId = saveResponse.data.id;
        setSavedProviderId(providerId);
      } else {
        // 更新现有提供商的配置
        await axios.put(`/api/v1/llm-providers/${providerId}`, {
          name: llmName,
          base_url: llmBaseUrl,
          api_key: llmApiKey,
        });
      }

      // 测试连接
      const response = await axios.post('/api/v1/llm-providers/test', {
        provider_id: providerId
      });

      setHealthStatus(response.data);

      if (response.data.success) {
        setMessage(`连接成功！延迟: ${response.data.latency_ms?.toFixed(0)}ms`);
      } else {
        setMessage(`连接失败: ${response.data.error}`);
      }
    } catch (error: any) {
      setHealthStatus({
        success: false,
        error: (error.response?.data?.detail || error.message) as string
      });
      setMessage(`连接失败: ${error.response?.data?.detail || error.message}`);
    }

    setIsTestingHealth(false);
    setTimeout(() => setMessage(''), 5000);
  };

  const fetchModelsFromProvider = async () => {
    if (!llmApiKey) {
      setMessage('请先输入 API Key');
      setTimeout(() => setMessage(''), 3000);
      return;
    }

    setIsLoadingModels(true);
    try {
      // 确保提供商已保存
      let providerId = savedProviderId;

      if (!providerId) {
        const saveResponse = await axios.post('/api/v1/llm-providers/', {
          name: llmName,
          base_url: llmBaseUrl,
          api_key: llmApiKey,
          is_default: false,
        });
        providerId = saveResponse.data.id;
        setSavedProviderId(providerId);
      } else {
        // 更新配置
        await axios.put(`/api/v1/llm-providers/${providerId}`, {
          name: llmName,
          base_url: llmBaseUrl,
          api_key: llmApiKey,
        });
      }

      // 获取最新模型列表
      const response = await axios.post('/api/v1/models/fetch-from-provider', null, {
        params: { provider_id: providerId }
      });

      if (response.data.models && response.data.models.length > 0) {
        setModels(response.data.models);
        setFilteredModels(response.data.models);
        setMessage(`成功获取 ${response.data.models.length} 个模型`);
      } else {
        setMessage('API 返回的模型列表为空，使用默认列表');
        await loadCommonModels();
      }
    } catch (error: any) {
      console.error('Failed to fetch models:', error);
      setMessage(`获取模型列表失败: ${error.response?.data?.detail || error.message}，使用默认列表`);
      await loadCommonModels();
    }
    setIsLoadingModels(false);
    setTimeout(() => setMessage(''), 5000);
  };

  const handleSaveLLM = async () => {
    if (!llmApiKey) {
      setMessage('请输入 API Key');
      setTimeout(() => setMessage(''), 3000);
      return;
    }

    setSaving(true);
    try {
      if (savedProviderId) {
        // 更新现有提供商
        await axios.put(`/api/v1/llm-providers/${savedProviderId}`, {
          name: llmName,
          base_url: llmBaseUrl,
          api_key: llmApiKey,
          is_default: true,
        });
      } else {
        // 创建新提供商
        const response = await axios.post('/api/v1/llm-providers/', {
          name: llmName,
          base_url: llmBaseUrl,
          api_key: llmApiKey,
          is_default: true,
        });
        setSavedProviderId(response.data.id);
      }
      setMessage('LLM 配置已保存');
    } catch (error) {
      setMessage('保存失败: ' + (error as any).message);
    }
    setSaving(false);
    setTimeout(() => setMessage(''), 3000);
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b bg-card">
        <div className="container mx-auto px-6 py-4">
          <button
            onClick={() => navigate(`/projects/${projectId}`)}
            className="flex items-center gap-2 text-muted-foreground hover:text-foreground transition mb-4"
          >
            <ArrowLeft className="w-4 h-4" />
            返回项目
          </button>

          <h1 className="text-2xl font-bold">项目设置</h1>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-6 py-8 max-w-3xl">
        {message && (
          <div className={`mb-4 p-3 border rounded-lg text-sm flex items-center gap-2 ${
            healthStatus?.success
              ? 'bg-green-10 border-green-20 text-green-600'
              : healthStatus?.success === false
              ? 'bg-red-10 border-red-20 text-red-600'
              : 'bg-primary/10 border-primary/20'
          }`}>
            {healthStatus?.success === true && <CheckCircle className="w-4 h-4" />}
            {healthStatus?.success === false && <XCircle className="w-4 h-4" />}
            {message}
          </div>
        )}

        {/* 项目信息 */}
        <section className="mb-8">
          <h2 className="text-lg font-semibold mb-4">项目信息</h2>
          <div className="space-y-4 p-6 bg-card border border-border rounded-lg">
            <div>
              <label className="block text-sm font-medium mb-2">项目名称</label>
              <input
                type="text"
                defaultValue={project?.name || ''}
                className="w-full px-4 py-2 bg-background border border-input rounded-lg focus:outline-none focus:ring-2 focus:ring-ring"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-2">项目描述</label>
              <textarea
                defaultValue={project?.description || ''}
                rows={3}
                className="w-full px-4 py-2 bg-background border border-input rounded-lg focus:outline-none focus:ring-2 focus:ring-ring resize-none"
              />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">类型</label>
                <input
                  type="text"
                  defaultValue={project?.genre || ''}
                  placeholder="如: 玄幻、科幻、都市..."
                  className="w-full px-4 py-2 bg-background border border-input rounded-lg focus:outline-none focus:ring-2 focus:ring-ring"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">目标字数</label>
                <input
                  type="number"
                  defaultValue={project?.target_word_count || ''}
                  placeholder="如: 100000"
                  className="w-full px-4 py-2 bg-background border border-input rounded-lg focus:outline-none focus:ring-2 focus:ring-ring"
                />
              </div>
            </div>
          </div>
        </section>

        {/* LLM 配置 */}
        <section>
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <Server className="w-5 h-5" />
            LLM 提供商配置
          </h2>
          <div className="space-y-4 p-6 bg-card border border-border rounded-lg">
            <p className="text-sm text-muted-foreground">
              配置你的 OpenAI API 兼容服务，用于 AI 生成内容。
            </p>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">提供商名称</label>
                <input
                  type="text"
                  value={llmName}
                  onChange={(e) => setLlmName(e.target.value)}
                  placeholder="如: OpenAI, Grok, AIHubMix"
                  className="w-full px-4 py-2 bg-background border border-input rounded-lg focus:outline-none focus:ring-2 focus:ring-ring"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">API 地址</label>
                <input
                  type="text"
                  value={llmBaseUrl}
                  onChange={(e) => setLlmBaseUrl(e.target.value)}
                  placeholder="如: https://api.openai.com/v1"
                  className="w-full px-4 py-2 bg-background border border-input rounded-lg focus:outline-none focus:ring-2 focus:ring-ring"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium mb-2 flex items-center gap-2">
                <Key className="w-4 h-4" />
                API Key
              </label>
              <input
                type="password"
                value={llmApiKey}
                onChange={(e) => setLlmApiKey(e.target.value)}
                placeholder="sk-..."
                className="w-full px-4 py-2 bg-background border border-input rounded-lg focus:outline-none focus:ring-2 focus:ring-ring"
              />
              <p className="text-xs text-muted-foreground mt-1">
                你的 API Key 将安全存储在本地数据库中
              </p>
            </div>

            {/* 健康度测试 */}
            <div className="flex items-center gap-4 p-4 bg-secondary/50 rounded-lg">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-sm font-medium">连接状态</span>
                  {healthStatus && (
                    <span className={`flex items-center gap-1 text-xs ${
                      healthStatus.success ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {healthStatus.success ? (
                        <>
                          <CheckCircle className="w-3 h-3" />
                          可用
                        </>
                      ) : (
                        <>
                          <XCircle className="w-3 h-3" />
                          不可用
                        </>
                      )}
                    </span>
                  )}
                </div>
                {healthStatus?.success && healthStatus.latency_ms && (
                  <div className="text-xs text-muted-foreground">
                    响应延迟: {healthStatus.latency_ms.toFixed(0)}ms
                  </div>
                )}
                {healthStatus?.error && (
                  <div className="text-xs text-red-600">
                    {healthStatus.error}
                  </div>
                )}
              </div>
              <button
                onClick={testConnection}
                disabled={isTestingHealth || !llmApiKey}
                className="flex items-center gap-2 px-4 py-2 bg-card border border-input rounded-lg hover:bg-secondary transition disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {isTestingHealth ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    测试中...
                  </>
                ) : (
                  <>
                    <RefreshCw className="w-4 h-4" />
                    测试连接
                  </>
                )}
              </button>
            </div>

            {/* 模型选择 */}
            <div>
              <label className="block text-sm font-medium mb-2">选择模型</label>
              <div className="relative">
                <button
                  onClick={() => setShowModelDropdown(!showModelDropdown)}
                  className="w-full px-4 py-2 bg-background border border-input rounded-lg focus:outline-none focus:ring-2 focus:ring-ring flex items-center justify-between"
                >
                  <span>{selectedModel}</span>
                  <ChevronDown className="w-4 h-4" />
                </button>

                {showModelDropdown && (
                  <div className="absolute z-10 w-full mt-1 bg-card border border-border rounded-lg shadow-lg max-h-80 overflow-hidden">
                    {/* 搜索框 */}
                    <div className="p-2 border-b border-border">
                      <div className="relative">
                        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                        <input
                          type="text"
                          value={searchKeyword}
                          onChange={(e) => setSearchKeyword(e.target.value)}
                          placeholder="搜索模型..."
                          className="w-full pl-10 pr-4 py-2 bg-background border border-input rounded-lg focus:outline-none focus:ring-2 focus:ring-ring text-sm"
                        />
                      </div>
                    </div>

                    {/* 刷新按钮 */}
                    <div className="p-2 border-b border-border flex items-center justify-between">
                      <span className="text-xs text-muted-foreground">
                        {filteredModels.length} 个模型
                      </span>
                      <button
                        onClick={fetchModelsFromProvider}
                        disabled={isLoadingModels || !llmApiKey}
                        className="flex items-center gap-1 text-xs px-3 py-1.5 bg-secondary hover:bg-secondary/80 rounded-lg transition disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        <RefreshCw className={`w-3 h-3 ${isLoadingModels ? 'animate-spin' : ''}`} />
                        从 API 获取最新
                      </button>
                    </div>

                    {/* 模型列表 */}
                    <div className="max-h-60 overflow-y-auto">
                      {isLoadingModels ? (
                        <div className="p-4 text-center text-sm text-muted-foreground">
                          <Loader2 className="w-5 h-5 mx-auto mb-2 animate-spin" />
                          加载中...
                        </div>
                      ) : filteredModels.length > 0 ? (
                        filteredModels.map((model) => (
                          <button
                            key={model.id}
                            onClick={() => {
                              setSelectedModel(model.id);
                              setShowModelDropdown(false);
                            }}
                            className={`w-full px-4 py-3 text-left hover:bg-secondary transition ${
                              selectedModel === model.id ? 'bg-secondary' : ''
                            }`}
                          >
                            <div className="flex items-center justify-between">
                              <div>
                                <div className="font-medium text-sm">{model.name}</div>
                                <div className="text-xs text-muted-foreground">{model.id}</div>
                              </div>
                              <div className="text-right">
                                <div className="text-xs px-2 py-0.5 bg-primary/10 text-primary rounded">
                                  {model.provider}
                                </div>
                                <div className="text-xs text-muted-foreground mt-1">
                                  {model.context >= 100000
                                    ? `${(model.context / 1000).toFixed(0)}K`
                                    : model.context} ctx
                                </div>
                              </div>
                            </div>
                          </button>
                        ))
                      ) : (
                        <div className="p-4 text-center text-sm text-muted-foreground">
                          未找到匹配的模型
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div className="flex gap-3">
              <button
                onClick={handleSaveLLM}
                disabled={saving || !llmApiKey}
                className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 transition disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Save className="w-4 h-4" />
                {saving ? '保存中...' : '保存配置'}
              </button>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}

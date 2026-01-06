import { Routes, Route, Navigate } from 'react-router-dom';
import { useAppStore } from '@/store';
import { useEffect } from 'react';
import ProjectsPage from '@/pages/ProjectsPage';
import ProjectPage from '@/pages/ProjectPage';
import ProjectSettingsPage from '@/pages/ProjectSettingsPage';
import EditorPage from '@/pages/EditorPage';

function App() {
  const theme = useAppStore((state) => state.theme);

  // 应用主题
  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
  }, [theme]);

  return (
    <div className="min-h-screen bg-background text-foreground">
      <Routes>
        <Route path="/" element={<Navigate to="/projects" replace />} />
        <Route path="/projects" element={<ProjectsPage />} />
        <Route path="/projects/:projectId" element={<ProjectPage />} />
        <Route path="/projects/:projectId/settings" element={<ProjectSettingsPage />} />
        <Route path="/editor/:projectId" element={<EditorPage />} />
        <Route path="/editor/:projectId/:nodeId" element={<EditorPage />} />
      </Routes>
    </div>
  );
}

export default App;

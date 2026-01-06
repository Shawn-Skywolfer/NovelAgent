// Electron 预加载脚本
const { contextBridge } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  // 可以在这里暴露一些安全的 API 给渲染进程
  platform: process.platform,
  version: process.versions.electron,
});

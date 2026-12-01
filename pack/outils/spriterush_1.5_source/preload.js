/* SpriteRush — safe bridge between the page and the main process. */
'use strict';
const { contextBridge, ipcRenderer, webUtils } = require('electron');

// errors from the main process arrive as "Error invoking remote method 'x': Error: ..." — keep the readable part
const call = (ch, ...args) =>
  ipcRenderer.invoke(ch, ...args).catch((e) => {
    throw new Error(String((e && e.message) || e).replace(/^Error invoking remote method '[^']*': (\w*Error: )?/, ''));
  });

contextBridge.exposeInMainWorld('native', {
  isDesktop: true,
  openFiles: (o) => ipcRenderer.invoke('dlg:open', o),
  saveDialog: (o) => ipcRenderer.invoke('dlg:save', o),
  pickFolder: (o) => ipcRenderer.invoke('dlg:folder', o),
  readFile: (p) => call('fs:read', p),
  writeFile: (p, data) => call('fs:write', p, data),
  readAsset: (rel) => call('fs:asset', rel),
  paths: () => ipcRenderer.invoke('app:paths'),
  getSettings: () => ipcRenderer.invoke('settings:get'),
  setSettings: (s) => ipcRenderer.invoke('settings:set', s),
  bootInfo: () => ipcRenderer.invoke('boot:info'),
  rendererReady: () => ipcRenderer.send('renderer:ready'),
  setTitle: (t) => ipcRenderer.send('win:title', t),
  setDirty: (d) => ipcRenderer.send('win:dirty', d),
  onCloseRequest: (cb) => ipcRenderer.on('close:request', () => cb()),
  closeReply: (ok) => ipcRenderer.send('close:reply', !!ok),
  showItemInFolder: (p) => ipcRenderer.invoke('shell:show', p),
  autosave: (data) => ipcRenderer.invoke('autosave:write', data),
  autosaveInfo: () => ipcRenderer.invoke('autosave:info'),
  readAutosave: () => ipcRenderer.invoke('autosave:read'),
  clearAutosave: () => ipcRenderer.invoke('autosave:clear'),
  apiStart: (o) => ipcRenderer.invoke('api:start', o),
  apiStop: () => ipcRenderer.invoke('api:stop'),
  apiStatus: () => ipcRenderer.invoke('api:status'),
  onApiRequest: (cb) => ipcRenderer.on('api:req', (e, req) => cb(req)),
  apiRespond: (id, payload) => ipcRenderer.send('api:res', id, payload),
  onOpenFile: (cb) => ipcRenderer.on('open:file', (e, f) => cb(f)),
  onClaudeRequest: (cb) => ipcRenderer.on('app:claude', () => cb()),
  pathForFile: (file) => {
    try {
      return webUtils.getPathForFile(file);
    } catch (e) {
      return null;
    }
  },
});

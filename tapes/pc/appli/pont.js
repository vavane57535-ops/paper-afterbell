// Le seul lien entre le jeu et la fenêtre : quitter.
const { contextBridge, ipcRenderer } = require('electron'); contextBridge.exposeInMainWorld('tapes', { quitte: () => ipcRenderer.send('quitte') });

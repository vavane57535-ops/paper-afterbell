// Les seuls liens entre le jeu et la fenêtre : quitter, et savoir qu'un dossier de musique existe à côté du jeu.
const { contextBridge, ipcRenderer } = require('electron'); contextBridge.exposeInMainWorld('tapes', { musique: true, quitte: () => ipcRenderer.send('quitte') });

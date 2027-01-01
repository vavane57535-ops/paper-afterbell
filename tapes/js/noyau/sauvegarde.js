// Sauvegarde locale versionnée. Chaque bande a sa propre clé : si l'une est illisible, les autres ne bougent pas.
const V = 1, CLE = 'tapes.v1.', memoire = {}; let dispo = true; try { localStorage.setItem(CLE + 't', '1'); localStorage.removeItem(CLE + 't'); } catch { dispo = false; }
const brut = k => dispo ? localStorage.getItem(CLE + k) : memoire[k] ?? null, ecrit = (k, t) => { if (dispo) try { localStorage.setItem(CLE + k, t); return; } catch { /* plein : on garde en mémoire */ } memoire[k] = t; };
// rend { ok, d } ; ok = false si la donnée existe mais ne se lit pas (elle est mise de côté, jamais écrasée en silence)
export function lis(k, defaut) { const t = brut(k); if (t === null) return { ok: true, d: structuredClone(defaut) }; try { const j = JSON.parse(t); if (j.v !== V || typeof j.d !== 'object') throw 0; return { ok: true, d: { ...structuredClone(defaut), ...j.d } }; } catch { ecrit(k + '.abimee', t); return { ok: false, d: structuredClone(defaut) }; } }
export const garde = (k, d) => ecrit(k, JSON.stringify({ v: V, d }));

/* Fiche de progression d'une bande :
   encours   : faits de la partie en cours (ou null)        reprise : point de reprise (ou null)
   derniere  : faits de la dernière partie terminée          fins    : { id : nombre de fois }
   indices   : { id : true }                                 jouee   : nombre de parties terminées
   montage   : version de l'épisode. La 01 a été refaite deux fois, les 05 à 15 et l'acte final une fois : ce qui a été trouvé dans l'ancien montage est gardé à part (anciennes), jamais mélangé. */
const VIDE = { encours: null, reprise: null, derniere: null, fins: {}, indices: {}, jouee: 0 };
const MONTAGE = { 1: 3, ...Object.fromEntries([5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16].map(n => [n, 2])) }; const remonte = (d, m) => { if ((d.montage || 1) === m) return d; const vu = d.jouee || d.reprise || Object.keys(d.indices).length; return vu ? { ...structuredClone(VIDE), montage: m, remontee: true, anciennes: { fins: d.fins, jouee: d.jouee } } : { ...d, montage: m }; };
export const bande = n => { const r = lis('bande.' + n, VIDE); return { ...remonte(r.d, MONTAGE[n] || 1), abimee: !r.ok }; };
export const gardeBande = (n, d) => { const { abimee, ...x } = d; garde('bande.' + n, x); };
// l'acte final a changé avec la 1.1 : la fin d'avant ne compte plus, la nouvelle doit pouvoir se lancer toute seule
export const local = () => { const d = lis('local', { details: [], ouvertures: 0, saisonFinie: false, intro: 0, introReprise: null }).d; if (d.finale && d.finV !== 2) { d.finale = 0; delete d.finId; } return d; };
export const gardeLocal = d => garde('local', d);

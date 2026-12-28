// Noms de sons demandés par le code et absents de sons_liste.py.  node outils/sons_utiles.mjs
import fs from 'fs'; const R = new URL('..', import.meta.url).pathname, L = new Set([...fs.readFileSync(R + 'outils/sons_liste.py', 'utf8').matchAll(/^\s*'([a-z0-9_]+)':/gm)].map(m => m[1])), M = new Map();
const F = [...fs.readdirSync(R + 'js').map(f => 'js/' + f), ...fs.readdirSync(R + 'js/chapitres').map(f => 'js/chapitres/' + f)].filter(f => f.endsWith('.js'));
const T = [/(?:joue|boucle|flux|musiqueJoue|ambianceJoue|son|musique|ambiance|partout|bruitage)\(\s*'([a-z0-9_]+)'/g, /\b(?:son|sonne|cri|pas|musique|mus|ambiance|amb|boucle|bruitage)\s*:\s*'([a-z0-9_]+)'/g];
for (const f of F) { const s = fs.readFileSync(R + f, 'utf8'); for (const t of T) for (const m of s.matchAll(t)) if (!L.has(m[1])) (M.get(m[1]) || M.set(m[1], new Set()).get(m[1])).add(f.replace(/^js\/(chapitres\/)?/, '')); }
for (const [n, f] of [...M].sort()) console.log(n.padEnd(22), [...f].join(' '));
console.log(M.size, 'absents,', L.size, 'dans la liste');

// Sort de textes.js tout ce qui se dit à la radio : une ligne JSON par fichier de voix.
import { RAD, OBJ } from '../js/nuit/textes.js';
const L = []; const un = (t, g) => t.replace(/\{([^|}]*)\|([^}]*)\}/g, (m, a, b) => g ? b : a);
const met = (n, t, de) => { L.push({ n, t: un(t, 0), de }); if (/\{/.test(t)) L.push({ n: n + '_g', t: un(t, 1), de }); };
for (const [k, r] of Object.entries(RAD)) r.l.forEach((q, i) => { const de = r.de || 'agetha'; if (Array.isArray(q)) { met(`v_${k}_${i}`, q[0], de); for (const h in q[1]) met(`v_${k}_${i}_${h}`, q[1][h], de); } else met(`v_${k}_${i}`, q, de); });
for (const [k, o] of Object.entries(OBJ)) (o.h || []).forEach((q, i) => { if (typeof q === 'string') met(`v_h_${k}_${i}`, q, 'agetha'); else { met(`v_h_${k}_${i}`, q[0], 'agetha'); for (const h in q[1]) met(`v_h_${k}_${i}_${h}`, q[1][h], 'agetha'); } });
console.log(JSON.stringify(L));

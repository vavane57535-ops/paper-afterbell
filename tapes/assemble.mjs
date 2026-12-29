// Assemble le jeu prêt à emballer (page, code réuni, ressources) dans un dossier : node assemble.mjs dossier
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const ici = import.meta.dirname, D = path.resolve(process.argv[2] || 'jeu-assemble'), O = path.resolve(process.env.OUTILS || path.join(ici, 'node_modules')), { build } = createRequire(path.join(O, 'x.js'))('esbuild');
if (fs.existsSync(D)) throw new Error('Le dossier existe déjà : ' + D); fs.mkdirSync(D, { recursive: true });
// chaque bande reste un morceau à part, chargé quand on l'insère
await build({ entryPoints: { jeu: path.join(ici, 'js/main.js') }, bundle: true, splitting: true, minify: true, format: 'esm', target: 'es2022', charset: 'utf8', outdir: D, chunkNames: 'bandes/[name]-[hash]', nodePaths: [O], legalComments: 'eof', logLevel: 'error' });
fs.copyFileSync(path.join(ici, 'index.html'), path.join(D, 'index.html')); for (const d of ['css', 'res']) fs.cpSync(path.join(ici, d), path.join(D, d), { recursive: true }); console.log(D);

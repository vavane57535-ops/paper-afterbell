// Fabrique la version PC : tout le jeu dans un seul fichier HTML, à ouvrir d'un double-clic.
// node pc/build.mjs [sortie] ; esbuild est cherché dans node_modules ou dans le dossier donné par ESBUILD.
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const ici = path.resolve(import.meta.dirname, '..'), sortie = path.resolve(process.argv[2] || 'paper-bastion-pc.html'), lis = f => fs.readFileSync(path.join(ici, f)), { build, transform } = createRequire(path.join(process.env.ESBUILD || ici, 'x.js'))('esbuild');
const js = (await build({ entryPoints: [path.join(ici, 'js/main.js')], bundle: true, minify: true, format: 'iife', target: 'es2020', charset: 'utf8', write: false })).outputFiles[0].text;
let css = lis('css/style.css').toString().replace(/url\(\.\.\/(vendor\/[^)]+\.woff2)\)/g, (_, f) => `url(data:font/woff2;base64,${lis(f).toString('base64')})`); css = (await transform(css, { loader: 'css', minify: true, charset: 'utf8' })).code;
const sur = s => s.replace(/<\/(script)/gi, '<\\/$1').replace(/<!--/g, '<\\!--'), licences = fs.readdirSync(path.join(ici, 'vendor')).filter(f => /^LICENSE/.test(f)).map(f => lis('vendor/' + f).toString().replace(/--+>?/g, '—')).join('\n\n');
let h = lis('index.html').toString(); const met = (a, b) => { if (!h.includes(a)) throw new Error('Introuvable dans index.html : ' + a); h = h.replace(a, () => b); };
met('<link rel="stylesheet" href="css/style.css">', `<style>${css}</style>`); met('<script type="module" src="js/main.js"></script>', `<script>${sur(lis('vendor/peerjs.min.js').toString())}</script>\n<script>${sur(js)}</script>`); met('</html>', `</html>\n<!--\n${licences}\n-->`);
fs.writeFileSync(sortie, h); console.log(sortie, Math.round(h.length / 1024) + ' Ko');

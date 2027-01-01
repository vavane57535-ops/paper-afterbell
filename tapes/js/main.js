// Point d'entrée : passe du local audiovisuel à une bande et inversement. Aucune histoire ici.
import * as THREE from 'three';
import { Rendu } from './noyau/rendu.js';
import { commun } from './noyau/lumiere.js';
import { Entrees } from './noyau/entrees.js';
import { Sons } from './noyau/sons.js';
import { Hud } from './noyau/hud.js';
import { Menus } from './noyau/menus.js';
import { reglages as R, surReglage, reglagesAbimes } from './noyau/reglages.js';
import { bande, gardeBande, local, gardeLocal } from './noyau/sauvegarde.js';
import { BANDES, carteDe } from './bandes/index.js';
import { Local } from './local/local.js';

const q = new URLSearchParams(location.search), $ = s => document.querySelector(s);
// les images dessinées pour une bande (affiches, ciel, façade…) quittent la carte graphique avec elle ; celles qui sont gardées en réserve y remontent toutes seules.
// Même chose pour l’atlas des ombres : si une matière le garde après sa fin, le moteur le recrée et ne le rend jamais, 64 Mo à chaque partie.
const rendImages = g => g?.traverse(o => { for (const m of [o.material].flat()) { const t = m?.uniforms?.uImage?.value; if (t?.isTexture) t.dispose(); } });
class Jeu {
  constructor() {
    if (q.has('histoire')) R.mode = 'histoire'; if (q.has('legendes')) R.legendes = true;
    this.toile = $('#image'); this.rendu = new Rendu(this.toile); this.ent = new Entrees(this.toile); this.sons = new Sons('res/'); this.hud = new Hud($('#calque')); this.menus = new Menus($('#calque')); this.menus.son = n => this.sons.joue(n, { sys: true, v: .5 }); this.hud.montre(false); this.etat = 'titre'; this.pause = false; this.test = q.has('test'); this.ent.sansVerrou = q.has('sansverrou'); this.tt = 0; this.n = 0;
    surReglage((k, v) => this.applique(k, v)); for (const k of ['bande', 'lumi', 'contraste', 'secousses', 'cadre43', 'qualite']) this.applique(k, R[k]); addEventListener('resize', () => this.rendu.taille(innerWidth, innerHeight)); this.ent.surPerte = () => { if (this.etat !== 'bande' || this.pause) return; if (this.hud.carnetOuvert) this.hud.carnet(null); if (this.hud.lecture) { this.hud.lit(null); this.scene.joueur.fige = false; } this.metPause(); }; document.addEventListener('visibilitychange', () => { if (document.hidden && this.etat === 'bande' && !this.pause) this.metPause(); });
  }
  applique(k, v) { const r = this.rendu; if (k === 'bande') r.i.bande = v; if (k === 'lumi') r.lumi = v; if (k === 'contraste') r.contraste = v; if (k === 'secousses' || k === 'clignote') r.accrocs = R.secousses && R.clignote; if (k === 'cadre43') { r.cote = v ? 1 : 0; r.taille(innerWidth, innerHeight); } if (k === 'qualite' && r.q !== undefined) r.qualite(v); }
  async debut() {
    await Promise.all([this.sons.tableDe(), ...['700 20px Kalam', '400 20px Kalam', '600 20px Barlow', '400 20px Barlow'].map(f => document.fonts?.load?.(f).catch(() => {}))]); if (q.has('muet')) this.sons.debut = async () => {}; this.local = new Local(this); await this.local.charge(); $('#charge').classList.add('non'); this.dernier = performance.now(); requestAnimationFrame(t => this.boucle(t)); const un = q.get('bande'); if (q.has('intro')) { await this.sons.debut(); await this.intro({ neuf: q.has('neuf') }); return; } if (un) { await this.sons.debut(); await this.lance(+un, { direct: true, neuf: q.has('neuf') }); return; }
    const t = $('#titre'); t.classList.add('oui'); const va = async e => { if (e.type === 'keydown' && ['F11', 'F5', 'Tab', 'AltLeft'].includes(e.code)) return; removeEventListener('pointerdown', va); removeEventListener('keydown', va); t.classList.remove('oui'); await this.sons.debut(); if (!local().intro && !q.has('sansintro')) { $('#charge').classList.remove('non'); $('#charge').textContent = 'Chargement…'; try { await this.intro(); } catch (e) { console.error(e); $('#charge').classList.add('non'); this.scene = null; this.etat = 'local'; this.local.allume(); } } else { this.etat = 'local'; this.local.allume(); } if (reglagesAbimes) this.menus.liste('Réglages illisibles', [['D’accord', () => this.menus.ferme()]], { texte: 'Tes réglages n’ont pas pu être relus. Ceux d’origine sont utilisés ; l’ancienne version est gardée à part.' }); }; addEventListener('pointerdown', va); addEventListener('keydown', va); if (q.has('auto')) va({}); }
  // ── lecteur
  progres(n) { return bande(n); }
  async lance(n, o = {}) {
    const f = carteDe(n); if (!f?.scene || this.charge) return; this.charge = true; try { const p = bande(n); if (o.neuf) { p.reprise = null; p.encours = null; gardeBande(n, p); }
    const cam = new THREE.PerspectiveCamera(R.fov, 1, .04, 170), C = (await f.scene()).Scene, s = new C({ rendu: this.rendu, ent: this.ent, sons: this.sons, hud: this.hud, cam, base: 'res/', test: this.test }); try { await s.charge(); } catch (e) { rendImages(s.scene); s.lum?.libere(); throw e; } s.surIndice = k => { const d = bande(n); d.indices[k] = true; gardeBande(n, d); }; s.surSauve = d => { const x = bande(n); x.reprise = d; x.encours = { temps: d.temps, etape: d.etape }; gardeBande(n, x); }; s.surFin = id => this.termine(n, id); s.surCapture = () => this.rejoue(n);
    this.prete = { s, n, p }; this.lancee = false; if (o.direct) this.entre(); return s; } finally { this.charge = false; } }
  // la bande commence à tourner pendant que la caméra s'approche encore du téléviseur
  demarre() { const { s, n } = this.prete; this.lancee = true; this.rendu.i.noir = 1; this.ent.neuf.clear(); s.debut(bande(n).reprise); }
  // l'image du téléviseur remplit l'écran : on passe dans la bande
  entre() { const { s, n } = this.prete; if (!this.lancee) this.demarre(); this.prete = null; this.lancee = false; this.local.dort(); this.hud.montre(true); this.scene = s; this.n = n; this.etat = 'bande'; this.pause = false; this.menus.vide(); this.ent.prend(); }
  // après une capture : la bande saute en arrière, au dernier endroit sûr. Ce que l'on a appris reste.
  rejoue(n) { const s = this.scene, d = bande(n), r = d.reprise; if (!r) { s.debut(null); return; } d.reprise = s.reprend(r); gardeBande(n, d); s.debut(d.reprise); }
  // ── l'introduction : une scène sans cassette. Elle se joue une fois, on peut la passer, et la revoir depuis le menu
  async intro(o = {}) {
    if (this.charge) return; this.charge = true; try { const cam = new THREE.PerspectiveCamera(R.fov, 1, .04, 260), s = new (await import('./bandes/avant/index.js')).Avant({ rendu: this.rendu, ent: this.ent, sons: this.sons, hud: this.hud, cam, base: 'res/', test: this.test }); await s.charge(); const l = local(); if (o.neuf) { l.introReprise = null; gardeLocal(l); }
    s.surSauve = d => { const l = local(); l.introReprise = d; gardeLocal(l); }; s.surCapture = () => s.debut(local().introReprise); s.surFin = () => this.finIntro(); s.surIndice = () => {}; this.scene = s; this.n = 0; this.etat = 'bande'; this.pause = false; this.hud.r.classList.remove('dansLocal'); this.hud.montre(true); this.menus.vide(); this.rendu.i.noir = 1; this.ent.neuf.clear(); s.debut(local().introReprise); this.ent.prend(); $('#charge').classList.add('non'); } finally { this.charge = false; } }
  // depuis la liste des cassettes
  async revoisIntro() { if (this.charge || this.etat !== 'local') return; this.menus.vide(); this.local.dort(); const c = $('#charge'); c.textContent = 'Chargement…'; c.classList.remove('non'); try { await this.intro({ neuf: true }); } catch (e) { console.error(e); c.classList.add('non'); this.scene = null; this.etat = 'local'; this.local.allume(); } }
  finIntro() { const l = local(); l.intro++; l.introReprise = null; gardeLocal(l); this.pause = false; this.sons.pause(false); this.hud.r.classList.remove('gele'); this.quitte(); this.local.allume(); }
  // l'acte final : lui non plus n'a pas de cassette. Il reprend là où il s'est arrêté
  async acteFinal(o = {}) { if (this.charge || this.etat !== 'local') return; this.menus.vide(); this.ent.prend(); this.local.dort(); const c = $('#charge'); c.textContent = 'Chargement…'; c.classList.remove('non'); try { await this.lance(16, { neuf: o.neuf || !o.etape && !bande(16).reprise, direct: !o.etape }); if (o.etape) { const d = bande(16); d.reprise = { ...this.prete.s.etatNeuf(), etape: o.etape, uniques: ['cartons'] }; gardeBande(16, d); this.entre(); } c.classList.add('non'); } catch (e) { console.error(e); c.classList.add('non'); this.scene = null; this.etat = 'local'; this.local.allume(); } }
  metPause() {
    if (this.etat !== 'bande' || this.pause) return; this.pause = true; this.sons.pause(true); this.ent.rend(); this.hud.r.classList.add('gele'); const n = this.n, f = carteDe(n), nom = this.scene.titre || f?.titre, rep = n ? bande(n).reprise : local().introReprise; this.menus.liste('Pause', [['Reprendre', () => this.menus.ferme(), { un: 1 }], ['Réglages', () => this.menus.reglages()], ['Recommencer du début', () => this.menus.confirme('Recommencer ?', 'Tout repart du début. Les fins déjà trouvées restent.', 'Oui, recommencer', () => { this.menus.vide(); this.rembobine(); })], n ? [n > 15 ? 'Revenir dans la pièce' : 'Éjecter la cassette', () => { this.menus.vide(); this.ejecte(); }] : ['Passer l’introduction', () => { this.menus.vide(); this.finIntro(); }]], { texte: n && n < 16 ? `${String(n).padStart(2, '0')} — ${nom}` : nom, pied: !n ? '' : rep ? 'La partie est enregistrée au dernier objectif.' : n > 15 ? 'Pas encore d’enregistrement.' : 'Pas encore d’enregistrement : une cassette éjectée maintenant repartira du début.', fin: () => this.finPause() }); }
  finPause() { if (!this.pause) return; this.pause = false; this.sons.pause(false); this.hud.r.classList.remove('gele'); this.ent.neuf.clear(); if (this.etat === 'bande') this.ent.prend(); }
  rembobine() { this.finPause(); if (!this.n) { const l = local(); l.introReprise = null; gardeLocal(l); this.scene.debut(null); return; } const d = bande(this.n); d.reprise = null; d.encours = null; gardeBande(this.n, d); this.sons.joue('rembobine', { sys: true, v: .7 }); this.scene.debut(null); }
  ejecte() { this.pause = false; this.sons.pause(false); this.hud.r.classList.remove('gele'); this.quitte(); if (this.quittee > 15) this.local.retourFinal(); else this.local.retour({ n: this.quittee, ejecte: true }); }
  quitte() { this.quittee = this.n; rendImages(this.scene.scene); this.scene.libere(); commun.uAtlas.value = null; this.scene = null; this.n = 0; this.ent.rend(); this.rendu.i.noir = 0; this.rendu.i.accroc = 0; this.etat = 'local'; }
  async termine(n, id) { const e = this.scene.e, d = bande(n), f = carteDe(n), prem = d.jouee === 0; d.fins[id] = (d.fins[id] || 0) + 1; d.jouee++; d.derniere = { fin: id, morts: e.faits.captures || 0, temps: Math.round(e.temps) }; d.encours = null; d.reprise = null; gardeBande(n, d); if (n > 15) { const l = local(); l.finale = 1; l.finV = 2; l.finId = id; gardeLocal(l); } else if (prem) { const l = local(); if (!l.details.includes(n)) l.details.push(n); gardeLocal(l); } const note = await f.note?.(); this.quitte(); this.local.generique({ n, fin: id, temps: d.derniere.temps, note }); }
  // ── boucle
  boucle(t) { requestAnimationFrame(x => this.boucle(x)); const dt = Math.min(.05, Math.max(.001, (t - this.dernier) / 1000)); this.dernier = t; this.ips = Math.round((this.ips || 60) * .95 + .05 / dt); if (q.has('main')) return; this.image(dt); }
  pas(dt) { if (this.etat === 'bande') { if (this.ent.presse('pause') && !this.pause && !this.hud.carnetOuvert && !this.hud.lecture) this.metPause(); if (!this.pause) { this.scene.ips = this.ips; this.scene.maj(dt); } this.hud.souris(!this.pause && this.ent.veut && !this.ent.verrou && !this.ent.sansVerrou); } else this.local.maj(dt, this.etat !== 'titre'); this.ent.fin(); }
  image(dt) { this.pas(dt); const s = this.etat === 'bande' ? this.scene : this.local; if (this.etat !== 'titre' && s) this.rendu.image(s.scene, s.cam, this.pause ? .0001 : dt, { lum: s.lum, i: s.i, adapt: s.i ? 1 : undefined }); s?.apresImage?.(this.rendu.R.domElement); }
}
const jeu = window.jeu = new Jeu(); jeu.debut().catch(e => { console.error(e); const c = $('#charge'); c.classList.remove('non'); c.textContent = 'Le jeu n’a pas pu démarrer : ' + e.message; window.erreur = e.stack; });

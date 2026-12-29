// Point d'entrée : passe du local audiovisuel à une bande et inversement. Aucune histoire ici.
import * as THREE from 'three';
import { Rendu } from './noyau/rendu.js';
import { Entrees } from './noyau/entrees.js';
import { Sons } from './noyau/sons.js';
import { Hud } from './noyau/hud.js';
import { Menus } from './noyau/menus.js';
import { reglages as R, surReglage, reglagesAbimes } from './noyau/reglages.js';
import { bande, gardeBande, local, gardeLocal } from './noyau/sauvegarde.js';
import { BANDES } from './bandes/index.js';
import { Local } from './local/local.js';

const q = new URLSearchParams(location.search), $ = s => document.querySelector(s);
class Jeu {
  constructor() {
    if (q.has('histoire')) R.mode = 'histoire';
    this.toile = $('#image'); this.rendu = new Rendu(this.toile); this.ent = new Entrees(this.toile); this.sons = new Sons('res/'); this.hud = new Hud($('#calque')); this.menus = new Menus($('#calque')); this.menus.son = n => this.sons.joue(n, { sys: true, v: .5 }); this.hud.montre(false); this.etat = 'titre'; this.pause = false; this.test = q.has('test'); this.tt = 0; this.n = 0;
    surReglage((k, v) => this.applique(k, v)); for (const k of ['bande', 'lumi', 'contraste', 'cadre43', 'qualite']) this.applique(k, R[k]); addEventListener('resize', () => this.rendu.taille(innerWidth, innerHeight)); this.ent.surPerte = () => { if (this.etat === 'bande' && !this.pause) this.metPause(); }; document.addEventListener('visibilitychange', () => { if (document.hidden && this.etat === 'bande' && !this.pause) this.metPause(); });
  }
  applique(k, v) { const r = this.rendu; if (k === 'bande') r.i.bande = v; if (k === 'lumi') r.lumi = v; if (k === 'contraste') r.contraste = v; if (k === 'secousses' || k === 'clignote') r.accrocs = R.secousses && R.clignote; if (k === 'cadre43') { r.cote = v ? 1 : 0; r.taille(innerWidth, innerHeight); } if (k === 'qualite' && r.q !== undefined) r.qualite(v); }
  async debut() {
    await Promise.all([this.sons.tableDe(), document.fonts?.load?.('700 20px Kalam').catch(() => {}), document.fonts?.load?.('400 20px "Covered By Your Grace"').catch(() => {})]); if (q.has('muet')) this.sons.debut = async () => {}; this.local = new Local(this); await this.local.charge(); $('#charge').classList.add('non'); this.dernier = performance.now(); requestAnimationFrame(t => this.boucle(t)); const un = q.get('bande'); if (un) { await this.sons.debut(); await this.lance(+un, { direct: true, neuf: q.has('neuf') }); return; }
    const t = $('#titre'); t.classList.add('oui'); const va = async e => { if (e.type === 'keydown' && ['F11', 'F5', 'Tab', 'AltLeft'].includes(e.code)) return; removeEventListener('pointerdown', va); removeEventListener('keydown', va); t.classList.remove('oui'); await this.sons.debut(); this.etat = 'local'; this.local.allume(); if (reglagesAbimes) this.menus.liste('Réglages illisibles', [['D’accord', () => this.menus.ferme()]], { texte: 'Tes réglages n’ont pas pu être relus. Ceux d’origine sont utilisés ; l’ancienne version est gardée à part.' }); }; addEventListener('pointerdown', va); addEventListener('keydown', va); if (q.has('auto')) va({}); }
  // ── lecteur
  progres(n) { return bande(n); }
  async lance(n, o = {}) {
    const f = BANDES.find(b => b.n === n); if (!f?.scene || this.charge) return; this.charge = true; const p = bande(n); if (p.abimee && !o.neuf) { this.charge = false; this.menus.liste('Sauvegarde illisible', [['Recommencer cet épisode', () => { this.menus.ferme(); gardeBande(n, { encours: null, reprise: null, derniere: null, fins: {}, indices: {}, jouee: 0 }); this.lance(n, { ...o, neuf: true }); }, { un: 1 }], ['Annuler', () => this.menus.ferme()]], { texte: 'La progression de cette bande n’a pas pu être relue. Les autres bandes et les réglages ne sont pas touchés, et le fichier abîmé est gardé à part.' }); return; } if (o.neuf) { p.reprise = null; p.encours = null; gardeBande(n, p); }
    const cam = new THREE.PerspectiveCamera(R.fov, 1, .04, 170), C = (await f.scene()).Scene, s = new C({ rendu: this.rendu, ent: this.ent, sons: this.sons, hud: this.hud, cam, base: 'res/', test: this.test }); await s.charge(); s.surIndice = k => { const d = bande(n); d.indices[k] = true; gardeBande(n, d); }; s.surSauve = d => { const x = bande(n); x.reprise = d; x.encours = { faits: d.faits, temps: d.temps, phase: d.phase }; gardeBande(n, x); }; s.surFin = id => this.termine(n, id); s.surCapture = () => this.rejoue(n);
    this.prete = { s, n, p }; this.charge = false; if (o.direct) this.entre(); return s; }
  // l'image du téléviseur remplit l'écran : on passe dans la bande
  entre() { const { s, n } = this.prete; this.prete = null; this.local.dort(); this.scene = s; this.n = n; this.etat = 'bande'; this.pause = false; this.menus.vide(); s.debut(bande(n).reprise); if (!q.has('sansverrou')) this.ent.prend(); else this.ent.sansVerrou = true; }
  // après une capture : retour au début de la rencontre, avec les indices d'avant
  rejoue(n) { const s = this.scene, d = bande(n), i = { ...s.e.indices }, c = (s.e.faits.captures || 0) + 1; const r = d.reprise; r.indices = { ...r.indices, ...i }; r.faits.captures = c; r.message.entendu ||= s.e.message.entendu; if (s.e.message.entendu) r.message.neuf = false; r.temps = Math.max(r.temps, s.e.temps); s.histoire.pris = false; s.debut(r); s.annonce('La bande reprend au début de la visite. Ce que je sais est resté dans le carnet.', 6); }
  metPause() {
    if (this.etat !== 'bande' || this.pause) return; this.pause = true; this.sons.pause(true); this.ent.rend(); this.hud.r.classList.add('gele'); const f = BANDES.find(b => b.n === this.n); this.menus.liste('Pause', [['Reprendre', () => this.menus.ferme(), { un: 1 }], ['Réglages', () => this.menus.reglages()], ['Rembobiner l’épisode', () => this.menus.confirme('Rembobiner ?', 'L’épisode repart du début. Les fins et les indices déjà trouvés restent.', 'Oui, rembobiner', () => { this.menus.vide(); this.rembobine(); })], ['Éjecter la bande', () => { this.menus.vide(); this.ejecte(); }]], { texte: `${String(f.n).padStart(2, '0')} — ${f.titre}`, pied: 'Éjecter garde le dernier point de reprise.', fin: () => this.finPause() }); }
  finPause() { if (!this.pause) return; this.pause = false; this.sons.pause(false); this.hud.r.classList.remove('gele'); this.ent.neuf.clear(); if (this.etat === 'bande' && !q.has('sansverrou')) this.ent.prend(); }
  rembobine() { this.finPause(); const d = bande(this.n); d.reprise = null; d.encours = null; gardeBande(this.n, d); this.sons.joue('rembobine', { sys: true, v: .7 }); this.scene.debut(null); }
  ejecte() { this.pause = false; this.sons.pause(false); this.hud.r.classList.remove('gele'); this.quitte(); this.local.retour({ n: this.quittee, ejecte: true }); }
  quitte() { this.quittee = this.n; this.scene.libere(); this.scene = null; this.n = 0; this.ent.rend(); this.rendu.i.noir = 0; this.rendu.i.accroc = 0; this.etat = 'local'; }
  termine(n, id) { const s = this.scene, e = s.e, d = bande(n), prem = d.jouee === 0; d.fins[id] = (d.fins[id] || 0) + 1; const bonus = !!e.faits.coupe; if (bonus) d.fins.champ = (d.fins.champ || 0) + 1; d.jouee++; d.derniere = { fin: id, faits: { ...e.faits, photo: e.photo, message: e.message.entendu, ecoutes: e.message.ecoutes }, releve: e.releve, temps: Math.round(e.temps) }; d.encours = null; d.reprise = null; gardeBande(n, d); if (prem) { const l = local(); if (!l.details.includes(n)) l.details.push(n); gardeLocal(l); } this.quitte(); this.local.generique({ n, fin: id, bonus, releve: d.derniere.releve, temps: d.derniere.temps, prem }); }
  // ── boucle
  boucle(t) { requestAnimationFrame(x => this.boucle(x)); const dt = Math.min(.05, Math.max(.001, (t - this.dernier) / 1000)); this.dernier = t; this.ips = Math.round((this.ips || 60) * .95 + .05 / dt); if (q.has('main')) return; this.image(dt); }
  pas(dt) { if (this.etat === 'bande') { if (this.ent.presse('pause') && !this.pause && !this.hud.carnetOuvert && !this.hud.lecture) this.metPause(); if (!this.pause) { this.scene.ips = this.ips; this.scene.maj(dt); } } else this.local.maj(dt, this.etat !== 'titre'); this.ent.fin(); }
  image(dt) { this.pas(dt); const s = this.etat === 'bande' ? this.scene : this.local; if (this.etat !== 'titre' && s) this.rendu.image(s.scene, s.cam, this.pause ? .0001 : dt); }
}
const jeu = window.jeu = new Jeu(); jeu.debut().catch(e => { console.error(e); const c = $('#charge'); c.classList.remove('non'); c.textContent = 'Le jeu n’a pas pu démarrer : ' + e.message; window.erreur = e.stack; });

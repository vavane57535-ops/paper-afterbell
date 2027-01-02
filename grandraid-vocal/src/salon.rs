//! État partagé : qui est dans le vocal, qui parle, et les réglages. Le bot, le Discord de ce PC ou le micro écrivent, l'affichage lit.

use crate::config::{self, Config};
use parking_lot::Mutex;
use serde::Serialize;
use std::{collections::{BTreeMap, HashMap, VecDeque}, sync::atomic::{AtomicBool, AtomicU32, AtomicU64, AtomicU8, Ordering::Relaxed}, sync::OnceLock, time::Instant};
use voix::{Analyseur, Etat, Forme};

/// identifiants des persos de démonstration : 1..=10 ; le micro local : 20
pub const MICRO: u64 = 20;

#[derive(Clone, Debug, Default)]
pub struct Personne {
    pub nom: String,
    pub muet: bool,
    pub sourd: bool,
    pub etat: Etat,
    pub forme: Forme,
    pub ouverture: f32,
    pub db: f32,
    pub habitude: f32,
    pub voix: f32,
    pub paquets: u64,
    /// essai depuis la page : état forcé jusqu'à cet instant (secondes)
    pub essai: Option<(Etat, f64)>,
}

#[derive(Clone, Serialize, Default, Debug)]
pub struct Statut { pub etape: &'static str, pub message: String, pub bot: String, pub invitation: String, pub serveurs: Vec<String>, pub salon: String, pub appel: String }

#[derive(Clone, Debug, PartialEq)]
pub struct Membre { pub nom: String, pub muet: bool, pub sourd: bool }
/// Un appel : vocal de serveur, MP ou groupe
#[derive(Clone, Debug, Default)]
pub struct Appel { pub salon: u64, pub nom: String, pub gens: BTreeMap<u64, Membre> }
/// D'où viennent les voix : du bot (chacun séparément), ou du Discord de ce PC (MP, groupes, serveurs sans le bot)
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Source { Rien, Bot, Local }
/// `local` : None = pas branché, Some(None) = branché mais dans aucun appel
#[derive(Default)]
struct Appels { bot: Option<Appel>, local: Option<Option<Appel>> }
/// Ce que Discord a entendu de toi : dernier paquet reçu, dernière vraie voix, et s'il dit que tu parles en ce moment
#[derive(Clone, Copy, Default)]
pub struct Entendu { pub paquet: f64, pub voix: f64, pub parle: bool }

pub struct Partage {
    appels: Mutex<Appels>, source: AtomicU8,
    /// qui je suis, trouvé tout seul : d'après le Discord de ce PC, sinon le propriétaire du bot
    moi_auto: Mutex<[Option<u64>; 2]>,
    /// branchement sur le Discord de ce PC : étape et message
    pub local: Mutex<(&'static str, String)>,
    pub demande_local: tokio::sync::watch::Sender<u32>,
    pub micro_discord: Mutex<Option<String>>,
    /// mon perso suit mon micro en direct
    pub micro_moi: AtomicBool,
    entendu: Mutex<Entendu>,
    pub config: Mutex<Config>,
    pub gens: Mutex<BTreeMap<u64, Personne>>,
    pub statut: Mutex<Statut>,
    /// change quand la liste des gens ou les réglages changent
    pub rev: AtomicU32,
    pub edition: AtomicBool,
    pub caches: AtomicBool,
    pub micro: AtomicBool,
    pub fin: AtomicBool,
    a_sauver: AtomicU64,
    debut: Instant,
    reveil: OnceLock<Box<dyn Fn() + Send + Sync>>,
    pub jeton: tokio::sync::watch::Sender<String>,
    journal: Mutex<VecDeque<String>>,
    /// ce que les persos ont montré ces dernières minutes, pour les remettre dans les clips
    pub memoire: Mutex<crate::clips::Memoire>,
    pub clips: Mutex<Vec<crate::clips::Etat>>,
    /// petite bulle près de l'horloge
    pub annonce: Mutex<Option<(String, std::path::PathBuf)>>,
    /// pour mesurer : images montrées, temps passé à les préparer, et à les donner à Windows (ns)
    pub chrono: [AtomicU64; 3],
}

impl Partage {
    pub fn new(config: Config, jeton: String) -> Self {
        Self { appels: Default::default(), source: 0.into(), moi_auto: Default::default(), local: Default::default(), demande_local: tokio::sync::watch::channel(0).0, micro_discord: Default::default(), micro_moi: false.into(), entendu: Mutex::new(Entendu { paquet: -9.0, voix: -9.0, parle: false }), config: Mutex::new(config), gens: Default::default(), statut: Default::default(), rev: AtomicU32::new(1), edition: false.into(), caches: false.into(), micro: false.into(), fin: false.into(), a_sauver: 0.into(), debut: Instant::now(), reveil: OnceLock::new(), jeton: tokio::sync::watch::channel(jeton).0, journal: Default::default(), memoire: Default::default(), clips: Default::default(), annonce: Default::default(), chrono: Default::default() }
    }
    pub fn quand_ca_bouge(&self, f: impl Fn() + Send + Sync + 'static) { let _ = self.reveil.set(Box::new(f)); }
    pub fn reveille(&self) { if let Some(f) = self.reveil.get() { f() } }
    pub fn change(&self) { self.rev.fetch_add(1, Relaxed); self.reveille() }
    pub fn t(&self) -> f64 { self.debut.elapsed().as_secs_f64() }

    pub fn note(&self, m: impl Into<String>) {
        let l = format!("[{:>8.1}s] {}", self.t(), m.into());
        let mut j = self.journal.lock();
        if j.len() >= 300 { j.pop_front(); }
        j.push_back(l);
        let tout = j.iter().cloned().collect::<Vec<_>>().join("\r\n");
        drop(j);
        let _ = std::fs::write(config::dossier().join("journal.txt"), tout);
    }
    pub fn journal(&self) -> String { self.journal.lock().iter().cloned().collect::<Vec<_>>().join("\n") }

    /// Enregistre les réglages un peu plus tard (pas à chaque pixel de déplacement).
    pub fn sauve_bientot(&self) { self.a_sauver.store((self.t() * 1000.0) as u64 + 800, Relaxed); }
    pub fn sauve_si_besoin(&self, tout_de_suite: bool) {
        let a = self.a_sauver.load(Relaxed);
        if a != 0 && (tout_de_suite || self.t() * 1000.0 >= a as f64) { self.a_sauver.store(0, Relaxed); self.config.lock().clone().sauve() }
    }

    /// Ajoute ou met à jour quelqu'un, et lui trouve un perso s'il n'en a pas.
    pub fn arrive(&self, id: u64, nom: &str, muet: bool, sourd: bool) {
        {
            let mut g = self.gens.lock();
            let p = g.entry(id).or_insert_with(|| Personne { db: -90.0, habitude: -27.0, ..Default::default() });
            if p.nom == nom && p.muet == muet && p.sourd == sourd { return }
            (p.nom, p.muet, p.sourd) = (nom.to_string(), muet, sourd);
            if muet { (p.etat, p.forme, p.ouverture, p.db) = (Etat::Silence, Forme::Fermee, 0.0, -90.0) }
        }
        let presents: Vec<u64> = self.gens.lock().keys().copied().collect();
        let mut c = self.config.lock();
        let pris: Vec<String> = presents.iter().filter(|&&i| i != id).filter_map(|i| c.gens.get(&i.to_string())?.perso.clone()).collect();
        let g = c.gens.entry(id.to_string()).or_default();
        g.nom = nom.to_string();
        if g.perso.is_none() {
            // son perso à lui s'il existe, sinon le premier que personne n'a pris
            let dispo = crate::perso::paquets();
            let libre = || dispo.iter().find(|k| !pris.iter().any(|p| p == k.cle())).or_else(|| dispo.get(id as usize % dispo.len().max(1))).map_or("evan", |k| k.cle());
            g.perso = Some(config::devine(nom).filter(|n| crate::perso::paquet(n).is_some()).unwrap_or_else(libre).to_string());
        }
        drop(c);
        self.sauve_bientot();
        self.change();
    }
    pub fn part(&self, id: u64) { if self.gens.lock().remove(&id).is_some() { self.change() } }
    pub fn vide(&self, garde: impl Fn(u64) -> bool) { let mut g = self.gens.lock(); let n = g.len(); g.retain(|&i, _| garde(i)); let c = g.len() != n; drop(g); if c { self.change() } }

    // ---- qui je suis, et dans quel appel
    pub fn moi(&self) -> Option<u64> { self.moi_dans(&self.config.lock()) }
    pub fn moi_dans(&self, c: &Config) -> Option<u64> { c.moi.as_ref().and_then(|m| m.parse().ok()).or_else(|| { let a = self.moi_auto.lock(); a[0].or(a[1]) }) }
    pub fn moi_est(&self, k: usize, i: Option<u64>) { if std::mem::replace(&mut self.moi_auto.lock()[k], i) != i { self.accorde_gens(); self.change() } }
    pub fn local(&self, etape: &'static str, m: impl Into<String>) { *self.local.lock() = (etape, m.into()) }
    pub fn source(&self) -> Source { match self.source.load(Relaxed) { 1 => Source::Bot, 2 => Source::Local, _ => Source::Rien } }
    pub fn appel_bot(&self, a: Option<Appel>) { self.appels.lock().bot = a; self.accorde_gens() }
    pub fn appel_local(&self, a: Option<Option<Appel>>) { self.appels.lock().local = a; self.accorde_gens() }
    pub fn appel_change(&self, f: impl FnOnce(&mut Appel)) { if let Some(Some(a)) = &mut self.appels.lock().local { f(a) } self.accorde_gens() }
    /// Les persos affichés = les gens de MON appel. Je raccroche : plus personne, même si le bot est encore dans le vocal.
    pub fn accorde_gens(&self) {
        let moi = self.moi();
        let a = self.appels.lock();
        let bot = a.bot.as_ref().filter(|b| moi.is_none_or(|m| b.gens.contains_key(&m)));
        let (s, appel) = match (&a.local, bot) {
            (Some(Some(l)), Some(b)) if b.salon != l.salon => (Source::Local, Some(l)),
            (_, Some(b)) => (Source::Bot, Some(b)),
            (Some(Some(l)), None) => (Source::Local, Some(l)),
            _ => (Source::Rien, None),
        };
        let gens = appel.map(|a| a.gens.clone()).unwrap_or_default();
        let nom = appel.map(|a| a.nom.clone()).unwrap_or_default();
        drop(a);
        self.source.store(match s { Source::Rien => 0, Source::Bot => 1, Source::Local => 2 }, Relaxed);
        self.statut.lock().appel = nom;
        self.vide(|i| i <= MICRO || gens.contains_key(&i));
        for (i, m) in gens { self.arrive(i, &m.nom, m.muet, m.sourd) }
    }

    // ---- ce que Discord entend de moi, et les voix sans le son
    pub fn entendu(&self, oui: bool) { let t = self.t(); let mut e = self.entendu.lock(); e.parle = oui; if oui { (e.paquet, e.voix) = (t, t) } }
    pub fn ce_qui_est_entendu(&self) -> Entendu { let mut e = *self.entendu.lock(); if e.parle { let t = self.t(); (e.paquet, e.voix) = (t, t) } e }
    pub fn crie(&self, i: u64) -> bool { self.gens.lock().get(&i).is_some_and(|g| g.etat == Etat::Crie) }
    fn pose(&self, i: u64, e: Etat, f: Forme, o: f32) { let bouge = self.gens.lock().get_mut(&i).is_some_and(|g| { let b = (g.etat, g.forme) != (e, f) && !g.muet; if b { (g.etat, g.forme, g.ouverture) = (e, f, o) } b }); if bouge { self.reveille() } }
    /// On sait qu'il parle mais on n'a pas le son : des syllabes au hasard.
    pub fn bavarde(&self, i: u64, t: f64) {
        let h = |x: u64| { let mut h = (x ^ i.rotate_left(17)).wrapping_mul(0x9E37_79B9_7F4A_7C15); h ^= h >> 29; h = h.wrapping_mul(0xBF58_476D_1CE4_E5B9); h ^ h >> 32 };
        let x = t * (4.3 + (i % 7) as f64 * 0.12); let (k, f) = (h(x as u64), x.fract());
        let fort = [Forme::Petite, Forme::Entre, Forme::Ronde, Forme::Petite, Forme::Grande, Forme::Entre, Forme::Petite, Forme::Fermee][(k & 7) as usize];
        let (f, o) = if f < 0.2 || f > 0.72 { (if k >> 5 & 3 == 0 { Forme::Fermee } else { Forme::Entre }, 0.2) } else { (fort, 0.5) };
        self.pose(i, Etat::Parle, f, o)
    }
    pub fn tais(&self, i: u64) { self.pose(i, Etat::Silence, Forme::Fermee, 0.0) }

    /// Persos de démonstration, pour placer tout le monde sans être sur Discord.
    pub fn demo(&self, oui: bool) {
        if oui { for (i, f) in crate::perso::paquets().iter().enumerate() { let id = i as u64 + 1; self.config.lock().gens.entry(id.to_string()).or_default().perso = Some(f.cle().into()); self.arrive(id, f.nom(), false, false) } } else { self.vide(|i| !(1..=10).contains(&i)) }
    }
}

/// Une oreille par source (bot Discord, micro) : reçoit le son, met à jour les personnes, réveille l'affichage
/// seulement si quelque chose de visible change.
#[derive(Default)]
pub struct Oreille { an: HashMap<u64, (Analyseur, u32)>, rev: u32 }

impl Oreille {
    /// `son` : mono 16 kHz ; `None` : 20 ms sans paquet (il ne parle pas, Discord n'envoie rien).
    pub fn recoit(&mut self, p: &Partage, id: u64, son: Option<&[i16]>) {
        let rev = p.rev.load(Relaxed);
        if rev != self.rev { self.rev = rev; let c = p.config.lock(); for (i, (a, _)) in self.an.iter_mut() { a.reglages = c.reglages_voix(*i) } }
        if son.is_none() && !self.an.contains_key(&id) { return }
        if let Some(s) = son { let moi = p.moi() == Some(id); p.memoire.lock().entend(p.t(), moi as usize, s) }
        let (a, calme) = self.an.entry(id).or_insert_with(|| {
            let c = p.config.lock();
            let mut a = Analyseur::new(c.reglages_voix(id));
            if let Some(h) = c.gens.get(&id.to_string()).and_then(|g| g.habitude) { a.reprend_habitude(h) }
            (a, 0)
        });
        match son {
            Some(s) => { *calme = 0; a.pousse(s) }
            None => { if *calme >= 50 { return } *calme += 1; a.silence(20); if *calme == 50 && a.a_appris() { if let Some(g) = p.config.lock().gens.get_mut(&id.to_string()) { if g.habitude.is_none_or(|h| (h - a.habitude).abs() > 1.0) { g.habitude = Some(a.habitude); p.sauve_bientot() } } } }
        }
        let (e, f, o) = (a.etat(), a.forme(), a.ouverture());
        if son.is_some() && p.moi() == Some(id) { let t = p.t(); let mut x = p.entendu.lock(); x.paquet = t; if e != Etat::Silence { x.voix = t } }
        // mon perso suit déjà mon micro, sans attendre l'aller-retour par Discord
        let direct = p.micro_moi.load(Relaxed) && p.moi() == Some(id);
        let mut g = p.gens.lock();
        let Some(q) = g.get_mut(&id) else { return };
        if direct { q.paquets += son.is_some() as u64; return }
        let bouge = q.etat != e || q.forme != f || (q.ouverture - o).abs() > 0.12;
        if bouge { (q.etat, q.forme, q.ouverture) = (e, f, o) }
        (q.db, q.habitude, q.voix) = (a.niveau(), a.habitude, a.m.voix);
        q.paquets += son.is_some() as u64;
        drop(g);
        if bouge { p.reveille() }
    }
    pub fn oublie(&mut self, id: u64) { self.an.remove(&id); }
}

/// Mon perso suit mon micro : aucun délai. Mais seulement si Discord m'entend aussi (micro coupé, « appuyer pour parler »…).
pub struct MonMicro { an: Analyseur, rev: u32, parle: bool, debut: f64, vu: f64, confirme: bool, refuse: bool, mefiance: u32, rate: f64, avant: f64, vrai: bool }
impl MonMicro {
    pub fn new(p: &Partage) -> Self {
        let mut an = Analyseur::default();
        if let Some(h) = p.config.lock().habitude_micro { an.reprend_habitude(h) }
        Self { an, rev: 0, parle: false, debut: -9.0, vu: -9.0, confirme: false, refuse: false, mefiance: 0, rate: 0.0, avant: p.t(), vrai: true }
    }
    pub fn recoit(&mut self, p: &Partage, son: &[i16]) { let t = p.t(); self.recoit_a(p, son, t, p.ce_qui_est_entendu()) }
    fn recoit_a(&mut self, p: &Partage, son: &[i16], t: f64, r: Entendu) {
        let Some(moi) = p.moi() else { return };
        let rev = p.rev.load(Relaxed);
        if rev != self.rev { self.rev = rev; self.an.reglages = voix::Reglages { gain_db: 0.0, ..p.config.lock().reglages_voix(moi) } }
        p.memoire.lock().entend(t, 1, son);
        self.an.pousse(son);
        let dt = (t - self.avant).clamp(0.0, 0.1); self.avant = t;
        let voix = self.an.etat() != Etat::Silence;
        if voix { if !self.parle { self.debut = t } self.vu = t } else { (self.confirme, self.refuse) = (false, false) }
        self.parle = voix;
        // Discord m'entend depuis un moment et ce micro n'entend rien : ce n'est pas le bon, on repasse par Discord
        if t - r.voix < 0.1 && t - self.vu > 0.7 { self.rate += dt } else if voix && t - r.voix < 0.4 { self.rate = 0.0 }
        let vrai = self.rate < 1.5;
        if vrai != self.vrai { self.vrai = vrai; if !vrai { p.note("le micro choisi ne t'entend pas : ton perso suit Discord") } }
        p.micro_moi.store(vrai, Relaxed);
        if !vrai { return }
        let entendu = t - r.paquet < 0.5;
        let montre = voix && (entendu || (self.mefiance < 2 && t - self.debut < 0.4));
        if voix && entendu && !self.confirme { self.confirme = true; self.mefiance = self.mefiance.saturating_sub(1) }
        if voix && !montre && !self.confirme && !self.refuse { self.refuse = true; self.mefiance = (self.mefiance + 2).min(6) }
        let (e, f, o) = if montre { (self.an.etat(), self.an.forme(), self.an.ouverture()) } else { (Etat::Silence, Forme::Fermee, 0.0) };
        let mut g = p.gens.lock();
        let Some(q) = g.get_mut(&moi).filter(|q| !q.muet) else { return };
        let bouge = q.etat != e || q.forme != f || (q.ouverture - o).abs() > 0.12;
        if bouge { (q.etat, q.forme, q.ouverture) = (e, f, o) }
        (q.db, q.habitude, q.voix) = (self.an.niveau(), self.an.habitude, self.an.m.voix);
        drop(g);
        if bouge { p.reveille() }
    }
    pub fn fini(&mut self, p: &Partage) { p.micro_moi.store(false, Relaxed); if self.an.a_appris() { p.config.lock().habitude_micro = Some(self.an.habitude); p.sauve_bientot() } }
    /// Faut-il écouter mon micro en ce moment ? Seulement dans un appel, et micro ouvert.
    pub fn utile(p: &Partage) -> bool { let c = { let c = p.config.lock(); c.micro_moi && c.montrer_moi }; c && p.source() != Source::Rien && p.moi().is_some_and(|m| p.gens.lock().get(&m).is_some_and(|g| !g.muet)) }
}

#[cfg(test)]
mod essais {
    use super::*;
    #[test]
    fn rien_ne_reveille_l_affichage_en_silence() {
        std::env::set_var("GRANDRAID_DOSSIER", std::env::temp_dir().join("grv-essai"));
        let p = std::sync::Arc::new(Partage::new(Config::default(), String::new()));
        p.arrive(500, "Luna", false, false);
        p.arrive(501, "Inconnu", false, false);
        let perso = |i: &str| p.config.lock().gens[i].perso.clone().unwrap();
        if crate::perso::paquet("luna").is_some() { assert_eq!(perso("500"), "luna"); assert_ne!(perso("501"), "luna") }
        assert!(crate::perso::paquet(&perso("501")).is_some());
        let n = std::sync::Arc::new(AtomicU32::new(0));
        let m = n.clone();
        p.quand_ca_bouge(move || { m.fetch_add(1, Relaxed); });
        let mut o = Oreille::default();
        for _ in 0..200 { o.recoit(&p, 500, Some(&[0; 320])); o.recoit(&p, 501, None) }
        assert_eq!(n.load(Relaxed), 0);
        assert_eq!(p.gens.lock()[&500].etat, Etat::Silence);
    }

    fn membre(nom: &str) -> Membre { Membre { nom: nom.into(), muet: false, sourd: false } }
    fn appel(salon: u64, gens: &[u64]) -> Appel { Appel { salon, nom: format!("s{salon}"), gens: gens.iter().map(|i| (*i, membre(&format!("m{i}")))).collect() } }
    #[test]
    fn quand_je_raccroche_il_n_y_a_plus_personne() {
        std::env::set_var("GRANDRAID_DOSSIER", std::env::temp_dir().join("grv-essai"));
        let p = Partage::new(Config::default(), String::new());
        let la = |p: &Partage| p.gens.lock().keys().copied().collect::<Vec<_>>();
        // propriétaire du bot = moi, trouvé tout seul
        p.moi_est(1, Some(900));
        p.appel_bot(Some(appel(5, &[900, 901, 902])));
        assert_eq!((p.source(), la(&p)), (Source::Bot, vec![900, 901, 902]));
        // je pars, le bot reste avec les autres
        p.appel_bot(Some(appel(5, &[901, 902])));
        assert_eq!((p.source(), la(&p)), (Source::Rien, vec![]));
        // appel privé : vu par le Discord de ce PC
        p.appel_local(Some(Some(appel(77, &[900, 903]))));
        assert_eq!((p.source(), la(&p), p.statut.lock().appel.clone()), (Source::Local, vec![900, 903], "s77".into()));
        p.appel_change(|a| { a.gens.insert(904, membre("x")); });
        assert_eq!(la(&p), [900, 903, 904]);
        // même vocal que le bot : ses voix séparées sont meilleures
        p.appel_bot(Some(appel(5, &[900, 901])));
        assert_eq!(p.source(), Source::Local);
        p.appel_local(Some(Some(appel(5, &[900, 901]))));
        assert_eq!(p.source(), Source::Bot);
        p.appel_bot(None); p.appel_local(Some(None));
        assert!(la(&p).is_empty());
        // « c'est moi » choisi à la main l'emporte
        p.config.lock().moi = Some("902".into());
        p.appel_bot(Some(appel(5, &[902]))); assert_eq!(la(&p), [902]);
    }
    fn parole() -> Vec<i16> { (0..16000 * 3).map(|i| { let t = i as f32 / 16000.0; let f0 = 130.0 + 18.0 * (t * 9.0).sin(); let s: f32 = (1..14).map(|k| (t * f0 * k as f32 * 6.283).sin() / (k as f32).sqrt() * if (k as f32 * f0 - 600.0).abs() < 300.0 { 2.0 } else { 0.7 }).sum(); (s * 1400.0 * (0.55 + 0.45 * (t * 28.0).sin())) as i16 }).collect() }
    #[test]
    fn mon_micro_sans_delai_mais_jamais_si_discord_ne_m_entend_pas() {
        std::env::set_var("GRANDRAID_DOSSIER", std::env::temp_dir().join("grv-essai"));
        let p = Partage::new(Config::default(), String::new());
        p.moi_est(1, Some(900)); p.appel_bot(Some(appel(5, &[900])));
        assert!(MonMicro::utile(&p));
        let (mut m, x, mut t) = (MonMicro::new(&p), parole(), 10.0);
        let mut joue = |son: &[i16], m: &mut MonMicro, r: &dyn Fn(f64) -> Entendu| { let t0 = t; let mut v = vec![]; for c in son.chunks(160) { t += 0.01; m.recoit_a(&p, c, t, r(t - t0)); v.push(p.gens.lock()[&900].etat != Etat::Silence) } v };
        let rien = |_: f64| Entendu { paquet: -9.0, voix: -9.0, parle: false };
        joue(&vec![0; 16000], &mut m, &rien);
        // Discord m'entend 200 ms plus tard : la bouche n'a pas attendu
        let mut t2 = 11.0; let _ = &mut t2;
        let v = joue(&x, &mut m, &|d| if d > 0.2 { Entendu { paquet: 1e9, voix: 1e9, parle: true } } else { rien(d) });
        let debut = v.iter().position(|b| *b).unwrap();
        assert!(debut <= 9, "ouvre après {} ms", debut * 10);
        assert!(v.iter().skip(40).filter(|b| **b).count() * 10 > (v.len() - 40) * 6);
        joue(&vec![0; 32000], &mut m, &rien);
        // « appuyer pour parler » relâché : au pire un sursaut la première fois, puis plus rien
        let v = joue(&x, &mut m, &rien); assert!(v.iter().filter(|b| **b).count() < 90, "{}", v.iter().filter(|b| **b).count());
        joue(&vec![0; 32000], &mut m, &rien);
        let v = joue(&x, &mut m, &rien); assert!(!v.iter().any(|b| *b));
        // mauvais micro : Discord m'entend, lui non
        joue(&vec![0; 16000 * 3], &mut m, &|_| Entendu { paquet: 1e9, voix: 1e9, parle: true });
        assert!(!p.micro_moi.load(Relaxed));
    }
}

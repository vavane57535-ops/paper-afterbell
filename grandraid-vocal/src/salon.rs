//! État partagé : qui est dans le vocal, qui parle, et les réglages. Le bot (ou le micro) écrit, l'affichage lit.

use crate::config::{self, Config};
use parking_lot::Mutex;
use serde::Serialize;
use std::{collections::{BTreeMap, HashMap, VecDeque}, sync::atomic::{AtomicBool, AtomicU32, AtomicU64, Ordering::Relaxed}, sync::OnceLock, time::Instant};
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
pub struct Statut { pub etape: &'static str, pub message: String, pub bot: String, pub invitation: String, pub serveurs: Vec<String>, pub salon: String }

pub struct Partage {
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
    /// pour mesurer : images montrées, temps passé à les préparer, et à les donner à Windows (ns)
    pub chrono: [AtomicU64; 3],
}

impl Partage {
    pub fn new(config: Config, jeton: String) -> Self {
        Self { config: Mutex::new(config), gens: Default::default(), statut: Default::default(), rev: AtomicU32::new(1), edition: false.into(), caches: false.into(), micro: false.into(), fin: false.into(), a_sauver: 0.into(), debut: Instant::now(), reveil: OnceLock::new(), jeton: tokio::sync::watch::channel(jeton).0, journal: Default::default(), chrono: Default::default() }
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
        let mut g = p.gens.lock();
        let Some(q) = g.get_mut(&id) else { return };
        let (e, f, o) = (a.etat(), a.forme(), a.ouverture());
        let bouge = q.etat != e || q.forme != f || (q.ouverture - o).abs() > 0.12;
        if bouge { (q.etat, q.forme, q.ouverture) = (e, f, o) }
        (q.db, q.habitude, q.voix) = (a.niveau(), a.habitude, a.m.voix);
        q.paquets += son.is_some() as u64;
        drop(g);
        if bouge { p.reveille() }
    }
    pub fn oublie(&mut self, id: u64) { self.an.remove(&id); }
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
}

//! Quel mouvement jouer, et quand : la voix choisit l'état, les gestes s'enchaînent sans se répéter et reviennent toujours à la pose calme.

use crate::Perso;
use voix::{Etat, Forme};

#[derive(Clone, Copy, PartialEq, Eq, Debug, Hash)]
pub struct Image { pub scene: u8, pub i: u16, pub yeux: u8, pub bouche: u8 }

pub struct Joue { noms: Vec<(String, usize, bool)>, gestes: Vec<u8>, scene: u8, i: usize, etat: Etat, alea: u32, clin: f64, dernier: u8, calme: u32, bouche: u8 }

impl Joue {
    pub fn new(p: &Perso, graine: u32) -> Self {
        let noms: Vec<_> = p.fiche.scenes.iter().map(|(n, s)| (n.clone(), s.images, s.boucle)).collect();
        let gestes = p.fiche.gestes.iter().filter_map(|g| noms.iter().position(|n| n.0 == *g)).map(|i| i as u8).collect();
        let mut j = Self { noms, gestes, scene: 0, i: 0, etat: Etat::Silence, alea: graine.wrapping_mul(2654435761) | 1, clin: 0.0, dernier: 255, calme: 99, bouche: 0 };
        j.scene = j.id("repos"); j.clin = 1.0 + 2.0 * j.hasard(); j
    }
    fn hasard(&mut self) -> f64 { self.alea ^= self.alea << 13; self.alea ^= self.alea >> 17; self.alea ^= self.alea << 5; (self.alea >> 8) as f64 / 16777216.0 }
    fn id(&self, n: &str) -> u8 { self.noms.iter().position(|x| x.0 == n).unwrap_or(0) as u8 }
    pub fn nom(&self, s: u8) -> &str { &self.noms[s as usize].0 }
    fn va(&mut self, n: &str) { self.scene = self.id(n); self.i = 0 }
    fn geste(&mut self) {
        let libres: Vec<u8> = self.gestes.iter().copied().filter(|&g| g != self.dernier).collect();
        if libres.is_empty() { return }
        self.dernier = libres[(self.hasard() * libres.len() as f64) as usize % libres.len()]; self.scene = self.dernier; self.i = 0;
    }
    /// À appeler une fois par image (voir `Fiche::ips`) ; `t` en secondes.
    pub fn suite(&mut self, t: f64, etat: Etat, forme: Forme) -> Image {
        self.calme = if etat == Etat::Parle { 0 } else { self.calme.saturating_add(1) };
        self.etat = etat;
        let fin = self.i >= self.noms[self.scene as usize].1;
        let n = self.noms[self.scene as usize].0.clone();
        match (etat, n.as_str()) {
            (Etat::Crie, "crie") | (Etat::Souffle, "souffle") => if fin { self.i = 0 },
            (Etat::Crie, "crie_debut") => if fin { self.va("crie") },
            (Etat::Crie, _) => self.va("crie_debut"),
            (Etat::Souffle, "souffle_debut") => if fin { self.va("souffle") },
            (Etat::Souffle, _) => self.va("souffle_debut"),
            (_, "crie") | (_, "crie_debut") => self.va("crie_fin"),
            (_, "souffle") | (_, "souffle_debut") => self.va("souffle_fin"),
            (Etat::Parle, "repos") => self.geste(),
            (_, _) => if fin { if self.calme < 10 { self.geste() } else { self.va("repos") } },
        }
        if t > self.clin + 0.20 { self.clin = t + 1.6 + 3.4 * self.hasard() }
        let c = t - self.clin;
        let yeux = if c < 0.0 { 0 } else if (0.06..0.14).contains(&c) { 2 } else { 1 };
        self.bouche = if etat == Etat::Parle { forme as u8 } else { 0 };
        let r = Image { scene: self.scene, i: self.i as u16, yeux, bouche: self.bouche };
        self.i += 1;
        r
    }
    /// Rien ne bouge plus que la respiration ?
    pub fn au_repos(&self) -> bool { self.noms[self.scene as usize].0 == "repos" }
}

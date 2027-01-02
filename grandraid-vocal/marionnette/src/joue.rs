//! Quel mouvement jouer, et quand. La voix choisit l'état ; un mouvement passe au suivant là où les deux poses se ressemblent
//! (tables calculées d'avance, voir atelier3d/joue3d.py), avec un fondu de trois images si l'écart se voit : rien ne saute, rien ne s'arrête net.

use crate::Perso;
use serde::Deserialize;
use std::collections::BTreeMap;
use voix::{Etat, Forme};

#[derive(Deserialize, Clone)]
pub struct Scene { pub images: usize, pub boucle: bool }
/// De quoi enchaîner les mouvements d'un perso : `passages[a][b][i]` = (image de b où arriver depuis l'image i de a, écart entre les deux poses).
#[derive(Deserialize, Clone)]
pub struct Plan { pub ips: u32, pub scenes: BTreeMap<String, Scene>, pub gestes: Vec<String>, #[serde(default)] pub passages: BTreeMap<String, BTreeMap<String, Vec<(u16, f32)>>> }

/// `avant` : image de l'ancien mouvement à mélanger, avec sa part (sur 4).
#[derive(Clone, Copy, PartialEq, Eq, Debug, Hash)]
pub struct Image { pub scene: u8, pub i: u16, pub yeux: u8, pub bouche: u8, pub avant: Option<(u8, u16, u8)> }

pub struct Joue {
    plan: Plan, noms: Vec<String>, gestes: Vec<u8>, scene: u8, i: usize, fondu: Option<(u8, usize, u8)>,
    alea: u32, clin: f64, dernier: u8, parle: u32, calme: u32, muet: u32, tenu: (Etat, u32),
}
/// écart de pose au-delà duquel un passage se verrait
const PROCHE: f32 = 0.40;

impl Joue {
    pub fn new(p: &Perso, graine: u32) -> Self {
        Self::selon(Plan { ips: p.fiche.ips, scenes: p.fiche.scenes.iter().map(|(n, s)| (n.clone(), Scene { images: s.images, boucle: s.boucle })).collect(), gestes: p.fiche.gestes.clone(), passages: BTreeMap::new() }, graine)
    }
    pub fn selon(plan: Plan, graine: u32) -> Self {
        let noms: Vec<String> = plan.scenes.keys().cloned().collect();
        let gestes = plan.gestes.iter().filter_map(|g| noms.iter().position(|n| n == g)).map(|i| i as u8).collect();
        let mut j = Self { plan, noms, gestes, scene: 0, i: 0, fondu: None, alea: graine.wrapping_mul(2654435761) | 1, clin: 0.0, dernier: 255, parle: 0, calme: 99, muet: 99, tenu: (Etat::Silence, 0) };
        j.scene = j.id("repos"); j.clin = 1.0 + 2.0 * j.hasard(); j
    }
    fn hasard(&mut self) -> f64 { self.alea ^= self.alea << 13; self.alea ^= self.alea >> 17; self.alea ^= self.alea << 5; (self.alea >> 8) as f64 / 16777216.0 }
    fn id(&self, n: &str) -> u8 { self.noms.iter().position(|x| x == n).unwrap_or(0) as u8 }
    pub fn nom(&self, s: u8) -> &str { &self.noms[s as usize] }
    pub fn ips(&self) -> u32 { self.plan.ips }
    fn long(&self) -> usize { self.plan.scenes[&self.noms[self.scene as usize]].images }
    /// meilleure arrivée dans `n` depuis l'image en cours
    fn passage(&self, n: &str) -> Option<(usize, f32)> {
        let v = self.plan.passages.get(self.nom(self.scene))?.get(n)?;
        v.get(self.i.min(v.len().checked_sub(1)?)).map(|p| (p.0 as usize, p.1))
    }
    fn va(&mut self, n: &str) {
        let (i, e) = self.passage(n).unwrap_or((0, 0.0));
        self.fondu = (e > 0.10).then_some((self.scene, self.i, 3));
        self.scene = self.id(n); self.i = i;
    }
    /// Un autre geste que le dernier, parmi ceux qui s'enchaînent bien d'ici (les deux premiers de la liste reviennent plus souvent).
    fn geste(&mut self, ecart: f32) -> bool {
        let mut sac = vec![];
        for (k, &g) in self.gestes.iter().enumerate() {
            if g == self.dernier || self.passage(self.nom(g)).is_some_and(|p| p.1 > ecart) { continue }
            sac.extend(std::iter::repeat_n(g, [3, 2].get(k).copied().unwrap_or(1)));
        }
        if sac.is_empty() { return false }
        let g = sac[(self.hasard() * sac.len() as f64) as usize % sac.len()];
        let n = self.nom(g).to_string(); self.va(&n); self.dernier = g; true
    }
    /// À appeler une fois par image (`ips` par seconde) ; `t` en secondes.
    pub fn suite(&mut self, t: f64, etat: Etat, forme: Forme) -> Image {
        let ips = self.plan.ips;
        // un cri ou un souffle qui faiblit un instant reste un cri ou un souffle
        let etat_tenu = match etat {
            Etat::Crie | Etat::Souffle => { self.tenu = (etat, if etat == Etat::Crie { ips / 4 } else { ips / 2 }); etat }
            _ if self.tenu.1 > 0 && !(self.tenu.0 == Etat::Souffle && etat == Etat::Parle) => { self.tenu.1 -= 1; self.tenu.0 }
            _ => { self.tenu.1 = 0; etat }
        };
        if etat_tenu == Etat::Parle { self.parle += 1; self.calme = 0 } else { self.calme = self.calme.saturating_add(1); if self.calme > ips / 3 { self.parle = 0 } }
        // images depuis que la bouche ne bouge plus : on le sait un peu avant que la parole soit déclarée finie
        self.muet = if etat_tenu == Etat::Parle && forme != Forme::Fermee { 0 } else { self.muet.saturating_add(1) };
        let (n, l) = (self.nom(self.scene).to_string(), self.long());
        let fin = self.i >= l; let geste = self.gestes.contains(&self.scene);
        match (etat_tenu, n.as_str()) {
            (_, "crie_debut") => if fin { self.va("crie") },
            (_, "souffle_debut") if etat_tenu != Etat::Crie => if fin { self.va("souffle") },
            (Etat::Crie, "crie") | (Etat::Souffle, "souffle") => if fin { self.i = 0 },
            (Etat::Crie, _) => self.va("crie_debut"),
            (_, "crie") => self.va("crie_fin"),
            (_, "souffle") => self.va("souffle_fin"),
            (Etat::Souffle, "crie_fin") if !fin => {}
            (Etat::Souffle, _) => self.va("souffle_debut"),
            // on ne part dans un geste que si la parole dure un peu
            (Etat::Parle, "repos") if self.parle > ips * 3 / 10 => { if !self.geste(PROCHE) && fin { self.i = 0 } }
            (_, "repos") => if fin { self.i = 0 },
            _ if fin => { if !(self.muet <= ips / 6 && self.geste(9.0)) { self.va("repos") } }
            // il parle encore : le geste suivant commence avant que celui-ci soit revenu au repos
            (Etat::Parle, _) if geste && self.muet <= ips / 6 && self.i + (ips as usize * 2 / 3) > l => { self.geste(PROCHE); }
            // il s'est tu alors que le geste commençait à peine : on ne le fait pas
            _ if geste && self.calme > 1 && self.passage("repos").is_some_and(|p| p.1 < 0.25) => self.va("repos"),
            // il s'est tu : on coupe vers la fin du geste dès que la pose s'y prête
            _ if geste && self.calme > ips * 2 / 5 => match self.passage("fin") {
                Some((j, e)) if e < 0.32 && j > self.i + ips as usize / 4 => { self.fondu = (e > 0.10).then_some((self.scene, self.i, 3)); self.i = j }
                // sinon il finit son geste un peu plus vite
                _ => if self.i % 2 == 0 && self.i + 12 < l { self.i += 1 },
            },
            _ => {}
        }
        if t > self.clin + 0.20 { self.clin = t + 1.6 + 3.4 * self.hasard() }
        let c = t - self.clin; let fixe = ["crie", "crie_debut", "souffle", "souffle_debut"].contains(&self.nom(self.scene));
        let yeux = if c < 0.0 || fixe { 0 } else if (0.06..0.14).contains(&c) { 2 } else { 1 };
        let bouche = if etat_tenu == Etat::Parle { forme as u8 } else { 0 };
        let avant = self.fondu.map(|(s, i, k)| (s, i.min(self.plan.scenes[self.nom(s)].images - 1) as u16, k));
        self.fondu = self.fondu.and_then(|(s, i, k)| (k > 1).then_some((s, i + 1, k - 1)));
        let r = Image { scene: self.scene, i: self.i as u16, yeux, bouche, avant };
        self.i += 1;
        r
    }
    /// Rien ne bouge plus que la respiration ?
    pub fn au_repos(&self) -> bool { self.nom(self.scene) == "repos" }
}

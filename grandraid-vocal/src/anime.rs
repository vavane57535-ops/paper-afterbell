//! Quelle image montrer et où, à l'instant t. Aucun calcul d'image ici : on choisit une des images prêtes
//! et on déplace la fenêtre de quelques pixels. Quand personne ne parle, `suite` dit de se rendormir.

use crate::perso::Vue;
use voix::{Etat, Forme};

pub struct Anime { etat: Etat, depuis: f64, avant: f64, y: f32, vy: f32, clin: f64, alea: u32, pub vue: Vue, pub dx: f32, pub dy: f32 }

pub struct Style { pub force: f32, pub clins: bool, pub respire: bool, pub ips: u32 }

impl Anime {
    pub fn new(graine: u32, t: f64) -> Self { let mut a = Self { etat: Etat::Silence, depuis: t, avant: t, y: 0.0, vy: 0.0, clin: 0.0, alea: graine.wrapping_mul(2654435761) | 1, vue: Vue::Repos, dx: 0.0, dy: 0.0 }; a.clin = t + 1.0 + 4.0 * a.hasard() as f64; a }
    fn hasard(&mut self) -> f32 { self.alea ^= self.alea << 13; self.alea ^= self.alea >> 17; self.alea ^= self.alea << 5; (self.alea >> 8) as f32 / 16777216.0 }

    /// Avance jusqu'à `t` (secondes). Rend le prochain moment utile (`None` : rien à faire avant un changement de voix).
    /// dx, dy : décalage en fraction de la hauteur du perso (dy négatif = vers le haut).
    pub fn avance(&mut self, t: f64, etat: Etat, forme: Forme, ouverture: f32, s: &Style) -> Option<f64> {
        let dt = (t - self.avant).clamp(0.0, 0.1) as f32;
        self.avant = t;
        if etat != self.etat {
            if self.etat == Etat::Silence && etat == Etat::Parle { self.vy -= 0.42 } // petit bond quand il prend la parole
            if etat == Etat::Crie { self.vy -= 0.75 }
            self.etat = etat;
            self.depuis = t;
        }
        let d = t - self.depuis;
        // ressort : suit la voix, revient tout seul
        let cible = match etat { Etat::Parle => -0.030 * ouverture, Etat::Crie => -0.035, Etat::Souffle => 0.010, Etat::Silence => 0.0 };
        let mut reste = dt;
        while reste > 0.0 { let p = reste.min(0.008); self.vy += ((cible - self.y) * 420.0 - self.vy * 26.0) * p; self.y += self.vy * p; reste -= p }
        self.y = self.y.clamp(-0.09, 0.03);

        let mut yeux = false;
        if s.clins && etat != Etat::Crie && etat != Etat::Souffle {
            if t >= self.clin + 0.13 { self.clin = t + 2.2 + 4.3 * self.hasard() as f64 } else if t >= self.clin { yeux = true }
        } else if t >= self.clin { self.clin = t + 1.5 }

        (self.dx, self.dy) = (0.0, self.y);
        self.vue = match etat {
            Etat::Crie => {
                let k = (1.0 - d as f32 * 0.5).max(0.55) * 0.016;
                self.dx = (self.hasard() * 2.0 - 1.0) * k;
                self.dy += (self.hasard() * 2.0 - 1.0) * k * 0.7;
                if d < 0.10 || (d / 0.12) as u64 % 2 == 1 { Vue::Cri2 } else { Vue::Cri1 }
            }
            Etat::Souffle => { self.dx = (d * 9.0).sin() as f32 * 0.004; if (d / 0.16) as u64 % 2 == 0 { Vue::Souffle1 } else { Vue::Souffle2 } }
            Etat::Parle => match (forme, yeux) { (Forme::Fermee, false) => Vue::Repos, (Forme::Fermee, true) => Vue::Clin, (Forme::Petite, false) => Vue::Petite, (Forme::Petite, true) => Vue::PetiteC, (Forme::Grande, false) => Vue::Grande, (Forme::Grande, true) => Vue::GrandeC, (Forme::Ronde, false) => Vue::Ronde, (Forme::Ronde, true) => Vue::RondeC },
            Etat::Silence => if yeux { Vue::Clin } else { Vue::Repos },
        };
        self.dx *= s.force;
        self.dy *= s.force;

        let image = 1.0 / s.ips.clamp(10, 60) as f64;
        if etat != Etat::Silence { return Some(t + image) }
        if self.y.abs() > 0.0012 || self.vy.abs() > 0.02 { return Some(t + image) }
        (self.y, self.vy) = (0.0, 0.0);
        self.dy = 0.0;
        let clin = s.clins.then_some(if yeux { self.clin + 0.131 } else { self.clin + 0.001 });
        if s.respire { self.dy = ((t * 1.9).sin() as f32 * 0.5 - 0.5) * 0.009 * s.force; return Some((t + 0.083).min(clin.unwrap_or(f64::MAX))) }
        clin
    }
}

#[cfg(test)]
mod essais {
    use super::*;
    const S: Style = Style { force: 1.0, clins: false, respire: false, ips: 30 };
    #[test]
    fn se_rendort_quand_personne_ne_parle() {
        let mut a = Anime::new(1, 0.0);
        assert!(a.avance(0.1, Etat::Silence, Forme::Fermee, 0.0, &S).is_none());
        let mut t = 0.1;
        for _ in 0..30 { t = a.avance(t, Etat::Parle, Forme::Grande, 0.8, &S).unwrap(); }
        assert_eq!(a.vue, Vue::Grande);
        assert!(a.dy < -0.01);
        let mut n = 0;
        while let Some(s) = a.avance(t, Etat::Silence, Forme::Fermee, 0.0, &S) { t = s; n += 1; assert!(n < 40, "doit se rendormir vite") }
        assert_eq!((a.vue, a.dy), (Vue::Repos, 0.0));
    }
    #[test]
    fn crie_et_souffle() {
        let mut a = Anime::new(2, 0.0);
        a.avance(0.02, Etat::Crie, Forme::Grande, 1.0, &S);
        assert_eq!(a.vue, Vue::Cri2);
        a.avance(1.0, Etat::Souffle, Forme::Fermee, 0.0, &S);
        assert_eq!(a.vue, Vue::Souffle1);
    }
}

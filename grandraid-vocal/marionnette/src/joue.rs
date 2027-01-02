//! Quel mouvement jouer, et quand. La voix choisit l'état ; un mouvement passe au suivant là où les deux poses se ressemblent
//! (tables calculées d'avance, voir atelier3d/joue3d.py), avec un fondu de trois images si l'écart se voit : rien ne saute, rien ne s'arrête net.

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
    plan: Plan, noms: Vec<String>, scene: u8, i: usize, fondu: Option<(u8, usize, u8)>,
    /// petits mouvements de parole (« parle1 »…), et grands gestes propres au perso
    petits: Vec<u8>, grands: Vec<u8>,
    /// gestes pas encore refaits depuis le dernier tour : on les voit tous avant d'en revoir un
    sac: Vec<u8>,
    /// images avant que le prochain petit mouvement, le prochain grand geste, ou une occupation en silence soient permis
    pause: u32, pause_grand: u32, ennui: u32,
    /// réglages : fait des gestes en parlant, cligne des yeux
    pub fait_gestes: bool, pub cligne: bool,
    /// vrai tant que seul le repos est prêt
    pub repos_seul: bool,
    alea: u32, clin: f64, dernier: u8, parle: u32, calme: u32, muet: u32, tenu: u32, bouche: u8, occupe: bool,
}
/// grands gestes qui vont aussi à quelqu'un qui écoute sans rien dire
const CALMES: [&str; 7] = ["tourne", "pense", "tempe", "cheveux", "croise", "gratte", "ecoute"];
/// écart de pose au-delà duquel un passage se verrait
const PROCHE: f32 = 0.40;

impl Joue {
    pub fn new(plan: Plan, graine: u32) -> Self {
        let noms: Vec<String> = plan.scenes.keys().cloned().collect();
        let (petits, grands) = plan.gestes.iter().filter_map(|g| noms.iter().position(|n| n == g)).map(|i| i as u8).partition(|&i| noms[i as usize].starts_with("parle"));
        let mut j = Self { plan, noms, petits, grands, sac: vec![], pause: 0, pause_grand: 0, ennui: 0, scene: 0, i: 0, fondu: None, fait_gestes: true, cligne: true, repos_seul: false, alea: graine.wrapping_mul(2654435761) | 1, clin: 0.0, dernier: 255, parle: 0, calme: 99, muet: 99, tenu: 0, bouche: 0, occupe: false };
        j.scene = j.id("repos"); j.clin = 1.0 + 2.0 * j.hasard(); (j.pause, j.pause_grand, j.ennui) = (j.entre(0.3, 1.2), j.entre(5.0, 14.0), j.entre(18.0, 60.0)); j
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
    /// Un nombre d'images au hasard entre deux durées (secondes)
    fn entre(&mut self, a: f64, b: f64) -> u32 { ((a + (b - a) * self.hasard()) * self.plan.ips as f64) as u32 }
    /// Commence un petit mouvement de parole, ou de temps en temps un grand geste ; jamais deux fois le même de suite.
    fn geste(&mut self, ecart: f32) -> bool {
        let grand = self.petits.is_empty() || (self.pause_grand == 0 && self.parle > self.plan.ips * 3 / 2);
        let g = if grand { self.grand(ecart, false) } else {
            let v: Vec<u8> = self.petits.iter().copied().filter(|&g| g != self.dernier && self.passage(self.nom(g)).is_none_or(|p| p.1 <= ecart)).collect();
            if v.is_empty() { None } else { Some(v[(self.hasard() * v.len() as f64) as usize % v.len()]) }
        };
        let Some(g) = g else { return false };
        let n = self.nom(g).to_string(); self.va(&n); self.dernier = g;
        // après un mouvement il reste un moment les bras au repos, et les grands gestes restent rares
        self.pause = if self.hasard() < 0.3 { 0 } else { self.entre(0.5, 2.6) };
        if grand { self.pause_grand = self.entre(11.0, 30.0) }
        self.ennui = self.entre(25.0, 75.0);
        true
    }
    fn grand(&mut self, ecart: f32, calme: bool) -> Option<u8> {
        if self.sac.is_empty() { self.sac = self.grands.clone() }
        let v: Vec<u8> = self.sac.iter().copied().filter(|&g| g != self.dernier && (!calme || CALMES.contains(&self.nom(g))) && self.passage(self.nom(g)).is_none_or(|p| p.1 <= ecart)).collect();
        if v.is_empty() { if calme || self.sac.len() < self.grands.len() { self.sac.clear() } return None }
        let g = v[(self.hasard() * v.len() as f64) as usize % v.len()];
        self.sac.retain(|x| *x != g); Some(g)
    }
    /// La bouche ne saute jamais de fermée à grande ouverte : elle passe par une ouverture intermédiaire.
    fn levres(&mut self, parle: bool, forme: Forme) -> u8 {
        const RANG: [u8; 5] = [0, 1, 2, 3, 2];
        let but = if parle { forme as u8 } else { 0 };
        let (a, b) = (RANG[self.bouche as usize % 5], RANG[but as usize]);
        self.bouche = if b > a + 1 { a + 1 } else if a > b + 1 { a - 1 } else { but };
        self.bouche
    }
    /// À appeler une fois par image (`ips` par seconde) ; `t` en secondes.
    pub fn suite(&mut self, t: f64, etat: Etat, forme: Forme) -> Image {
        let ips = self.plan.ips;
        // tant que le reste n'est pas prêt, il parle au repos
        let etat = match etat { Etat::Crie if self.repos_seul => Etat::Parle, e => e };
        // un cri qui faiblit un instant reste un cri
        let etat_tenu = if etat == Etat::Crie { self.tenu = ips / 4; etat } else if self.tenu > 0 { self.tenu -= 1; Etat::Crie } else { etat };
        if etat_tenu == Etat::Parle { self.parle += 1; self.calme = 0 } else { self.calme = self.calme.saturating_add(1); if self.calme > ips / 3 { self.parle = 0 } }
        // images depuis que la bouche ne bouge plus : on le sait un peu avant que la parole soit déclarée finie
        self.muet = if etat_tenu == Etat::Parle && forme != Forme::Fermee { 0 } else { self.muet.saturating_add(1) };
        let (n, l) = (self.nom(self.scene).to_string(), self.long());
        let fin = self.i >= l; let geste = self.petits.contains(&self.scene) || self.grands.contains(&self.scene);
        for p in [&mut self.pause_grand, &mut self.ennui] { *p = p.saturating_sub(1) }
        if n == "repos" { self.pause = self.pause.saturating_sub(1) }
        match (etat_tenu, n.as_str()) {
            (_, "crie_debut") => if fin { self.va("crie") },
            (Etat::Crie, "crie") => if fin { self.i = 0 },
            (Etat::Crie, _) => self.va("crie_debut"),
            (_, "crie") => self.va("crie_fin"),
            // on ne part dans un geste que si la parole dure un peu
            (Etat::Parle, "repos") if self.parle > ips * 3 / 10 && self.pause == 0 && self.fait_gestes && !self.repos_seul => { if !self.geste(PROCHE) && fin { self.i = 0 } }
            // personne ne lui parle, il s'occupe un peu
            (Etat::Silence, "repos") if self.ennui == 0 && self.fait_gestes && !self.repos_seul => {
                match self.grand(PROCHE, true) { Some(g) => { let n = self.nom(g).to_string(); self.va(&n); self.dernier = g; self.occupe = true; self.ennui = self.entre(35.0, 110.0) } None => if fin { self.i = 0 } }
            }
            (_, "repos") => if fin { self.i = 0 },
            _ if fin => self.va("repos"),
            // il parle encore : parfois le mouvement suivant commence avant que celui-ci soit revenu au repos
            (Etat::Parle, _) if geste && self.pause == 0 && self.fait_gestes && self.muet <= ips / 6 && self.i + (ips as usize * 2 / 3) > l => { self.geste(PROCHE); }
            // il fait ce geste sans parler : on le laisse aller au bout
            (Etat::Silence, _) if geste && self.occupe => {}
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
        let yeux = self.yeux(t);
        if etat_tenu != Etat::Silence || self.au_repos() { self.occupe = false }
        let bouche = self.levres(etat_tenu == Etat::Parle, forme);
        let avant = self.fondu.map(|(s, i, k)| (s, i.min(self.plan.scenes[self.nom(s)].images - 1) as u16, k));
        self.fondu = self.fondu.and_then(|(s, i, k)| (k > 1).then_some((s, i + 1, k - 1)));
        let r = Image { scene: self.scene, i: self.i as u16, yeux, bouche, avant };
        self.i += 1;
        r
    }
    fn yeux(&mut self, t: f64) -> u8 {
        if t > self.clin + 0.20 { self.clin = t + 1.6 + 3.4 * self.hasard() }
        let c = t - self.clin;
        if !self.cligne || c < 0.0 || ["crie", "crie_debut"].contains(&self.nom(self.scene)) { 0 } else if (0.06..0.14).contains(&c) { 2 } else { 1 }
    }
    /// La voix a changé entre deux images : la bouche à montrer tout de suite, sans attendre la suivante.
    pub fn bouche_de_suite(&mut self, etat: Etat, forme: Forme) -> Option<u8> {
        if etat == Etat::Crie || self.nom(self.scene).starts_with("crie") { return None }
        let a = self.bouche; (self.levres(etat == Etat::Parle, forme) != a).then_some(self.bouche)
    }
    /// Immobile (respiration coupée) : seuls les yeux clignent. Rend aussi l'heure du prochain changement.
    pub fn fige(&mut self, t: f64) -> (Image, Option<f64>) {
        let yeux = self.yeux(t); self.bouche = 0;
        let c = t - self.clin;
        let suite = if !self.cligne { None } else { Some(self.clin + if c < 0.0 { 0.001 } else if c < 0.06 { 0.061 } else if c < 0.14 { 0.141 } else { 0.201 }) };
        (Image { scene: self.scene, i: self.i.min(self.long() - 1) as u16, yeux, bouche: 0, avant: None }, suite)
    }
    /// Rien ne bouge plus que la respiration ?
    pub fn au_repos(&self) -> bool { self.nom(self.scene) == "repos" }
}

#[cfg(test)]
mod essais {
    use super::*;
    fn plan() -> Plan {
        serde_json::from_str(r#"{"ips":30,"gestes":["a","b","parle1","parle2"],"scenes":{"repos":{"images":60,"boucle":true},"a":{"images":70,"boucle":false},"b":{"images":80,"boucle":false},"parle1":{"images":90,"boucle":false},"parle2":{"images":70,"boucle":false},"crie_debut":{"images":15,"boucle":false},"crie":{"images":24,"boucle":true},"crie_fin":{"images":30,"boucle":false}}}"#).unwrap()
    }
    fn joue(j: &mut Joue, t: &mut f64, s: f64, e: Etat, f: Forme) -> Vec<(String, Image)> {
        (0..(s * 30.0) as usize).map(|_| { *t += 1.0 / 30.0; let i = j.suite(*t, e, f); assert!((i.i as usize) < j.plan.scenes[j.nom(i.scene)].images, "image hors du mouvement"); (j.nom(i.scene).to_string(), i) }).collect()
    }
    #[test]
    fn parle_crie_puis_revient() {
        for g in 1..40 {
            let (mut j, mut t) = (Joue::new(plan(), g), 0.0);
            assert!(joue(&mut j, &mut t, 1.0, Etat::Silence, Forme::Fermee).iter().all(|x| x.0 == "repos" && x.1.bouche == 0));
            let v = joue(&mut j, &mut t, 60.0, Etat::Parle, Forme::Grande);
            assert_eq!(v.iter().take(4).map(|x| x.1.bouche).collect::<Vec<_>>(), [1, 2, 3, 3], "la bouche s'ouvre par étapes");
            assert!(v.iter().skip(3).all(|x| x.1.bouche == 3));
            let part = |p: &dyn Fn(&str) -> bool| v.iter().filter(|x| p(&x.0)).count() as f32 / v.len() as f32;
            let (petits, grands, repos) = (part(&|n| n.starts_with("parle")), part(&|n| n == "a" || n == "b"), part(&|n| n == "repos"));
            assert!(petits > 0.25 && (0.02..0.35).contains(&grands) && repos > 0.15, "petits {petits} grands {grands} repos {repos}");
            // jamais deux fois le même mouvement de suite
            let mut suite: Vec<&str> = v.iter().map(|x| x.0.as_str()).filter(|n| *n != "repos").collect(); let n = suite.len(); suite.dedup(); assert!(suite.len() > 8 && suite.len() < n);
            let v = joue(&mut j, &mut t, 1.5, Etat::Crie, Forme::Grande);
            assert_eq!(v[0].0, "crie_debut");
            assert_eq!(v.last().unwrap().0, "crie");
            let v = joue(&mut j, &mut t, 6.0, Etat::Silence, Forme::Fermee);
            assert!(v.iter().any(|x| x.0 == "crie_fin"));
            assert!(j.au_repos());
            // en silence : surtout au repos, mais jamais une statue pendant des minutes
            let v = joue(&mut j, &mut t, 400.0, Etat::Silence, Forme::Fermee); let r = v.iter().filter(|x| x.0 == "repos").count() as f32 / v.len() as f32; assert!(r > 0.8 && v.iter().all(|x| x.1.bouche == 0), "{r}");
        }
    }
    #[test]
    fn repos_seul_et_sans_gestes() {
        let (mut j, mut t) = (Joue::new(plan(), 5), 0.0);
        j.repos_seul = true;
        assert!(joue(&mut j, &mut t, 2.0, Etat::Crie, Forme::Grande).iter().skip(4).all(|x| x.0 == "repos" && x.1.bouche == 3));
        (j.repos_seul, j.fait_gestes) = (false, false);
        assert!(joue(&mut j, &mut t, 3.0, Etat::Parle, Forme::Petite).iter().all(|x| x.0 == "repos"));
        let (mut a, mut vus) = (t, [0; 3]);
        for _ in 0..40 { let (i, s) = j.fige(a); vus[i.yeux as usize] += 1; let s = s.unwrap(); assert!(s > a && s < a + 6.0); a = s }
        assert!(vus.iter().all(|&n| n > 3), "{vus:?}");
    }
}

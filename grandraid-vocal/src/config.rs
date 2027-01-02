//! Réglages, gardés dans %APPDATA%\GrandRaidVocal\reglages.json

use crate::perso::Cadrage;
use serde::{Deserialize, Serialize};
use std::{collections::BTreeMap, path::PathBuf};

#[derive(Serialize, Deserialize, Clone, Copy, PartialEq, Eq, Debug, Default)]
#[serde(rename_all = "lowercase")]
pub enum Afficher { #[default] Toujours, Parle }

/// Ce que fait un perso quand personne ne parle
#[derive(Serialize, Deserialize, Clone, Copy, PartialEq, Eq, Debug, Default)]
#[serde(rename_all = "lowercase")]
pub enum Repos { Fluide, #[default] Eco, Fige }

#[derive(Serialize, Deserialize, Clone, Copy, PartialEq, Eq, Debug, Default)]
#[serde(rename_all = "lowercase")]
pub enum SiMuet { Normal, #[default] Gris, Cache }

/// Réglages d'une personne (clé : son identifiant Discord)
#[derive(Serialize, Deserialize, Clone, Debug)]
#[serde(default)]
pub struct Gens {
    pub nom: String,
    pub perso: Option<String>,
    pub taille: f32,
    pub cadrage: Option<Cadrage>,
    pub miroir: bool,
    pub opacite: f32,
    pub visible: bool,
    /// milieu du bas du perso, en pixels d'écran
    pub place: Option<[i32; 2]>,
    /// décalages par rapport aux réglages communs
    pub sensibilite: f32,
    pub cri: f32,
    pub gain: f32,
    /// volume habituel de sa voix (dBFS), appris tout seul
    pub habitude: Option<f32>,
    /// skin, cadre, effets
    pub tenue: crate::habit::Tenue,
}
impl Default for Gens {
    fn default() -> Self { Self { nom: String::new(), perso: None, taille: 1.0, cadrage: None, miroir: false, opacite: 1.0, visible: true, place: None, sensibilite: 0.0, cri: 0.0, gain: 0.0, habitude: None, tenue: Default::default() } }
}

#[derive(Serialize, Deserialize, Clone, Debug)]
#[serde(default)]
pub struct Config {
    /// jeton du bot, chiffré par Windows pour ce compte (illisible sur un autre PC)
    pub jeton: String,
    /// code secret de l'application et accès donné par Discord (pour les MP et les groupes), chiffrés pareil
    pub secret: String,
    pub acces: String,
    pub moi: Option<String>,
    /// mon perso suit mon micro en direct, sans attendre Discord
    pub micro_moi: bool,
    /// micro à écouter (vide : celui choisi dans Discord, sinon celui de Windows)
    pub micro_nom: String,
    pub habitude_micro: Option<f32>,
    /// hauteur des persos en % de la hauteur de l'écran
    pub hauteur: f32,
    pub cadrage: Cadrage,
    pub afficher: Afficher,
    pub si_muet: SiMuet,
    pub montrer_moi: bool,
    pub noms: bool,
    /// pseudo gravé sur les cadres qui ont une plaque
    pub noms_cadres: bool,
    pub contour: bool,
    pub opacite: f32,
    pub animation: f32,
    pub clins: bool,
    pub repos: Repos,
    pub gestes: bool,
    pub ips: u32,
    pub sensibilite: f32,
    pub cri_db: f32,
    pub touche_deplacer: String,
    pub touche_cacher: String,
    pub demarrage: bool,
    pub eco: bool,
    pub clips: crate::clips::Reglages,
    pub gens: BTreeMap<String, Gens>,
}
impl Default for Config {
    fn default() -> Self {
        Self { jeton: String::new(), secret: String::new(), acces: String::new(), moi: None, micro_moi: true, micro_nom: String::new(), habitude_micro: None, hauteur: 26.0, cadrage: Cadrage::Entier, afficher: Afficher::Toujours, si_muet: SiMuet::Gris, montrer_moi: true, noms: false, noms_cadres: true, contour: false, opacite: 1.0, animation: 1.0, clins: true, repos: Repos::Eco, gestes: true, ips: 30, sensibilite: 0.5, cri_db: 9.0, touche_deplacer: "Ctrl+Shift+F9".into(), touche_cacher: "Ctrl+Shift+F10".into(), demarrage: false, eco: true, clips: Default::default(), gens: BTreeMap::new() }
    }
}

pub fn dossier() -> PathBuf {
    let base = std::env::var_os("GRANDRAID_DOSSIER").map(PathBuf::from).or_else(|| std::env::var_os("APPDATA").map(|a| PathBuf::from(a).join("GrandRaidVocal"))).or_else(|| std::env::var_os("HOME").map(|h| PathBuf::from(h).join(".grandraid-vocal")));
    let d = base.unwrap_or_else(|| PathBuf::from("GrandRaidVocal"));
    let _ = std::fs::create_dir_all(d.join("persos"));
    d
}

impl Config {
    pub fn charge() -> Self {
        let p = dossier().join("reglages.json");
        match std::fs::read(&p).ok().map(|o| serde_json::from_slice::<Self>(&o)) {
            Some(Ok(mut c)) => { c.borne(); c }
            Some(Err(_)) => { let _ = std::fs::rename(&p, p.with_extension("abime.json")); Self::default() } // jamais perdu : gardé à côté
            None => Self::default(),
        }
    }
    pub fn sauve(&self) {
        let p = dossier().join("reglages.json");
        let t = p.with_extension("tmp");
        if let Ok(o) = serde_json::to_vec_pretty(self) { if std::fs::write(&t, o).is_ok() { let _ = std::fs::rename(&t, &p); } }
    }
    pub fn borne(&mut self) {
        let b = |x: &mut f32, a: f32, z: f32, d: f32| *x = if x.is_finite() { x.clamp(a, z) } else { d };
        b(&mut self.hauteur, 6.0, 90.0, 26.0);
        b(&mut self.opacite, 0.1, 1.0, 1.0);
        b(&mut self.animation, 0.0, 2.0, 1.0);
        b(&mut self.sensibilite, 0.0, 1.0, 0.5);
        b(&mut self.cri_db, 3.0, 20.0, 9.0);
        self.ips = if self.ips < 23 { 15 } else { 30 };
        for g in self.gens.values_mut() {
            b(&mut g.taille, 0.2, 4.0, 1.0);
            b(&mut g.opacite, 0.1, 1.0, 1.0);
            b(&mut g.sensibilite, -0.5, 0.5, 0.0);
            b(&mut g.cri, -10.0, 10.0, 0.0);
            b(&mut g.gain, -12.0, 24.0, 0.0);
        }
    }
    pub fn reglages_voix(&self, id: u64) -> voix::Reglages {
        let g = self.gens.get(&id.to_string());
        voix::Reglages { sensibilite: (self.sensibilite + g.map_or(0.0, |g| g.sensibilite)).clamp(0.0, 1.0), cri_db: (self.cri_db + g.map_or(0.0, |g| g.cri)).max(2.0), gain_db: g.map_or(0.0, |g| g.gain), ..Default::default() }
    }
}

/// Perso deviné d'après le pseudo (Raven = Ink, même personne).
pub fn devine(nom: &str) -> Option<&'static str> {
    let n: String = nom.to_lowercase().chars().map(|c| match c { 'é' | 'è' | 'ê' => 'e', 'à' | 'â' => 'a', 'î' | 'ï' => 'i', '0' => 'o', '1' => 'i', '3' => 'e', '4' => 'a', c => c }).filter(|c| c.is_alphanumeric()).collect();
    [("evan", "evan"), ("vavane", "evan"), ("raven", "ink"), ("ashura", "ashura"), ("luna", "luna"), ("erzo", "erzo"), ("hanane", "hanane"), ("sasaki", "sasaki"), ("darky", "darky"), ("ink", "ink")].iter().find(|(m, _)| n.contains(m)).map(|x| x.1)
}

#[cfg(test)]
mod essais {
    use super::*;
    #[test]
    fn devine_les_membres() {
        assert_eq!(devine("✨Lüna Luna✨"), Some("luna"));
        assert_eq!(devine("xX_Sasaki_Xx"), Some("sasaki"));
        assert_eq!(devine("Ink 🖤"), Some("ink"));
        assert_eq!(devine("toto"), None);
    }
    #[test]
    fn valeurs_folles_bornees() {
        let mut c: Config = serde_json::from_str(r#"{"hauteur":9999,"ips":1000,"gens":{"1":{"taille":-4}}}"#).unwrap();
        c.borne();
        assert_eq!((c.hauteur, c.ips, c.gens["1"].taille), (90.0, 30, 0.2));
    }
}

/// Milieu du premier trou assez large entre `gauche` et `droite` ; `autres` = (milieu, largeur) de ceux déjà posés.
/// `total` = largeur de tout le monde : si ça ne tient pas, on se serre dès le premier, et en dernier recours on prend l'endroit qui en cache le moins.
pub fn premiere_place(gauche: i32, droite: i32, large: i32, total: i32, autres: &[(i32, i32)]) -> i32 {
    for k in [10, 8, 6].into_iter().filter(|k| *k == 6 || total * k / 8 + 40 <= droite - gauche) {
        let (lg, mut x) = (large * k / 8, gauche);
        while x + lg < droite { match autres.iter().find(|a| a.0 - a.1 * k / 16 < x + lg && a.0 + a.1 * k / 16 > x) { Some(a) => x = a.0 + a.1 * k / 16 + 6, None => return x + lg / 2 } }
    }
    let cache = |m: i32| autres.iter().map(|a| ((large + a.1) / 2 - (m - a.0).abs()).max(0) as i64).map(|v| v * v).sum::<i64>();
    (gauche + large / 2..=(droite - large / 2).max(gauche + large / 2)).step_by(8).min_by_key(|m| cache(*m)).unwrap_or(gauche + large / 2)
}

#[cfg(test)]
mod essais_places {
    use super::premiere_place;
    #[test]
    fn chacun_a_sa_place() {
        for (largeurs, ecart) in [(vec![300, 320, 290, 280], 1.0), (vec![480, 450, 400, 380], 0.7), (vec![300; 7], 0.75), (vec![500; 6], 0.15)] {
            let mut pris: Vec<(i32, i32)> = vec![];
            let total = largeurs.iter().sum();
            for l in largeurs { let m = premiere_place(12, 1920, l, total, &pris); assert!(m - l * 3 / 8 >= 0 && m + l * 3 / 8 <= 1920); for a in &pris { assert!((m - a.0).abs() as f64 >= (l + a.1) as f64 / 2.0 * ecart, "{m} trop près de {a:?}") } pris.push((m, l)) }
        }
    }
}

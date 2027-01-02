//! Skins : on change les couleurs d'un perso zone par zone (fourrure, gants, chaussures…), ou toute sa matière (or, glace, ombre…), en gardant ses ombres et ses reflets.

use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

/// Ce qu'on a choisi pour quelqu'un. Vide = couleurs d'origine.
#[derive(Serialize, Deserialize, Clone, Debug, Default, PartialEq, Eq, Hash)]
#[serde(default)]
pub struct Skin { pub matiere: String, pub zones: BTreeMap<String, String> }
impl Skin {
    pub fn vide(&self) -> bool { (self.matiere.is_empty() || matiere(&self.matiere).is_none()) && self.zones.values().all(|c| couleur(c).is_none()) }
    /// pour le nom du dossier où ses images sont gardées
    pub fn signe(&self) -> String { if self.vide() { return String::new() } let mut h = 0xcbf2_9ce4_8422_2325u64; for b in format!("{self:?}4").bytes() { h = (h ^ b as u64).wrapping_mul(0x100_0000_01b3) } format!("-{:012x}", h >> 16) }
}

/// Une famille de couleurs d'un perso : teintes (degrés), saturation, clarté, et sa couleur moyenne.
/// `sauf` : teintes à laisser même presque grises (le reflet blanc sur une fourrure rouge n'est pas un gant).
struct Zone { cle: &'static str, nom: &'static str, t: [f32; 2], s: [f32; 2], v: [f32; 2], c: u32, sauf: Option<[f32; 2]> }
const fn z(cle: &'static str, nom: &'static str, t: [f32; 2], s: [f32; 2], v: [f32; 2], c: u32) -> Zone { Zone { cle, nom, t, s, v, c, sauf: None } }
const GRIS: [f32; 2] = [0.0, 360.0];
fn zones(perso: &str) -> &'static [Zone] {
    const EVAN: [Zone; 5] = [z("fourrure", "Fourrure", [192.0, 258.0], [0.42, 1.1], [0.0, 1.1], 0x2350C4), z("gants", "Gants et chaussettes", GRIS, [-0.1, 0.17], [0.16, 1.1], 0xC9C9D2), z("chaussures", "Chaussures", [338.0, 372.0], [0.5, 1.1], [0.0, 1.1], 0xA8202C), z("peau", "Peau", [-24.0, 44.0], [0.14, 0.54], [0.24, 1.1], 0xD9A488), z("yeux", "Yeux", [85.0, 172.0], [0.4, 1.1], [0.0, 1.1], 0x2FA24A)];
    const INK: [Zone; 5] = [z("fourrure", "Fourrure", GRIS, [-0.1, 0.19], [0.2, 1.1], 0xB4B2BE), z("pouvoir", "Pouvoir (lueurs)", [160.0, 194.0], [0.35, 1.1], [0.84, 1.1], 0x45F0E8), z("bottes", "Bottes", [168.0, 206.0], [0.4, 1.1], [0.0, 0.84], 0x17737F), z("semelles", "Haut des bottes", [208.0, 250.0], [0.3, 1.1], [0.0, 0.6], 0x1C2444), z("or", "Bracelets et museau", [14.0, 50.0], [0.35, 1.1], [0.0, 1.1], 0xBE8D45)];
    const LUNA: [Zone; 5] = [z("fourrure", "Fourrure", [236.0, 300.0], [0.3, 1.1], [0.0, 1.1], 0x8F5CEB), z("gants", "Gants et collants", GRIS, [-0.1, 0.18], [0.18, 1.1], 0xCBC8D4), z("chaussures", "Chaussures", [316.0, 368.0], [0.45, 1.1], [0.0, 1.1], 0xC03C62), z("flamme", "Flamme et yeux", [20.0, 62.0], [0.5, 1.1], [0.0, 1.1], 0xF0A828), z("peau", "Oreilles", [-20.0, 28.0], [0.22, 0.46], [0.4, 1.1], 0xCE9180)];
    const ERZO: [Zone; 5] = [z("fourrure", "Fourrure et chaussures", [330.0, 374.0], [0.55, 1.1], [0.0, 1.1], 0xA51A2C), Zone { sauf: Some([318.0, 395.0]), ..z("gants", "Gants", GRIS, [-0.1, 0.16], [0.18, 1.1], 0xC6C5CC) }, z("chaussettes", "Chaussettes", [68.0, 125.0], [0.45, 1.1], [0.0, 1.1], 0x54751A), z("jaune", "Museau et côtés", [15.0, 66.0], [0.28, 1.1], [0.0, 1.1], 0xC08F42), z("yeux", "Yeux", [250.0, 292.0], [0.4, 1.1], [0.0, 1.1], 0x5A22B4)];
    match perso { "evan" => &EVAN, "ink" => &INK, "luna" => &LUNA, "erzo" => &ERZO, _ => &[] }
}
/// Pour la page : zones d'un perso (clé, nom, couleur d'origine), et matières (clé, nom, couleur claire, couleur foncée).
pub fn liste_zones(perso: &str) -> Vec<(&'static str, &'static str, String)> { zones(perso).iter().map(|z| (z.cle, z.nom, format!("#{:06x}", z.c))).collect() }
type Matiere = (&'static str, &'static str, [u32; 4]);
pub const MATIERES: [Matiere; 12] = [
    ("or", "Or", [0x2E1500, 0xB06E0C, 0xFFCB3A, 0xFFF8D2]), ("argent", "Argent", [0x10131A, 0x65707F, 0xC3CEDB, 0xFFFFFF]), ("ombre", "Ombre", [0x040207, 0x150C26, 0x38225E, 0x9A7BE0]), ("glace", "Glace", [0x04182F, 0x2A78BE, 0xA0DEFF, 0xFFFFFF]),
    ("lave", "Lave", [0x0E0203, 0x86150A, 0xFF6418, 0xFFEB8C]), ("toxique", "Toxique", [0x051004, 0x1C6420, 0x74DC34, 0xF2FFB4]), ("bonbon", "Bonbon", [0x4A1F5E, 0xF0609F, 0xFFB4DC, 0xFFFFFF]), ("neon", "Néon", [0x08041C, 0x5414BE, 0xFF2CCB, 0x86F8FF]),
    ("emeraude", "Émeraude", [0x01180F, 0x07704A, 0x3CE29A, 0xE6FFF0]), ("statue", "Statue", [0x191816, 0x69665E, 0xADA99D, 0xE8E4D8]), ("nuit", "Nuit", [0x02040E, 0x14275E, 0x4C7BE0, 0xDCE8FF]), ("gris", "Noir et blanc", [0x000000, 0x555555, 0xAAAAAA, 0xFFFFFF]),
];
fn matiere(k: &str) -> Option<&'static [u32; 4]> { MATIERES.iter().find(|m| m.0 == k).map(|m| &m.2) }
/// « #rrvvbb » -> rouge, vert, bleu en 0..1
pub fn couleur(s: &str) -> Option<[f32; 3]> { let h = s.strip_prefix('#').filter(|h| h.len() == 6)?; u32::from_str_radix(h, 16).ok().map(rvb) }
pub fn rvb(c: u32) -> [f32; 3] { [16, 8, 0].map(|b| (c >> b & 255) as f32 / 255.0) }
fn lum(c: [f32; 3]) -> f32 { 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2] }
fn tsv([r, v, b]: [f32; 3]) -> [f32; 3] {
    let (x, n) = (r.max(v).max(b), r.min(v).min(b)); let d = x - n;
    if d < 1e-5 { return [0.0, 0.0, x] }
    let t = if x == r { ((v - b) / d).rem_euclid(6.0) } else if x == v { (b - r) / d + 2.0 } else { (r - v) / d + 4.0 };
    [t * 60.0, d / x, x]
}
/// 1 dans l'intervalle, 0 dehors, en douceur sur `d`
fn dans(x: f32, [a, b]: [f32; 2], d: f32) -> f32 { let f = |v: f32| { let v = v.clamp(0.0, 1.0); v * v * (3.0 - 2.0 * v) }; f((x - a) / d + 0.5) * f((b - x) / d + 0.5) }
impl Zone {
    fn poids(&self, [t, s, v]: [f32; 3]) -> f32 {
        let large = self.t[1] - self.t[0] >= 360.0;
        let pt = if large { 1.0 } else { [t - 360.0, t, t + 360.0].into_iter().map(|t| dans(t, self.t, 9.0)).fold(0.0, f32::max) };
        let sauf = self.sauf.map_or(0.0, |r| [t, t + 360.0].into_iter().map(|t| dans(t, r, 12.0)).fold(0.0, f32::max) * dans(s, [0.055, 2.0], 0.05));
        pt * dans(s, self.s, if large { 0.06 } else { 0.1 }) * dans(v, self.v, 0.06) * (1.0 - sauf)
    }
}
/// La même lumière sur une autre couleur : plus sombre à l'ombre, vers le blanc dans les reflets.
fn reteinte(c: [f32; 3], de: u32, vers: [f32; 3]) -> [f32; 3] {
    let (l, l0) = (lum(c), lum(rvb(de)));
    let clair = lum(vers);
    if l <= l0 { let k = (l / l0).powf(0.92); vers.map(|x| x * k) } else { let k = ((l - l0) / (1.0 - l0)).clamp(0.0, 1.0).powf(1.0 + 0.6 * (1.0 - clair)) * 0.92; vers.map(|x| x + (1.0 - x) * k) }
}
fn rampe(r: &[u32; 4], l: f32) -> [f32; 3] { let x = (l.clamp(0.0, 1.0).powf(0.82) * 3.0).min(2.9999); let (i, f) = (x as usize, x.fract()); let (a, b) = (rvb(r[i]), rvb(r[i + 1])); std::array::from_fn(|k| a[k] + (b[k] - a[k]) * f) }

const N: usize = 33;
/// Table de couleurs toute prête (33³) : une pour tout le corps, une autour des yeux, dont le blanc ne change jamais.
pub struct Palette { corps: Vec<[f32; 3]>, yeux: Vec<[f32; 3]> }
impl Palette {
    pub fn new(perso: &str, s: &Skin) -> Option<Self> {
        if s.vide() { return None }
        let m = matiere(&s.matiere);
        let zs: Vec<(&Zone, Option<[f32; 3]>)> = zones(perso).iter().map(|z| (z, s.zones.get(z.cle).and_then(|c| couleur(c)))).collect();
        let iris = if perso == "luna" || perso == "ink" { "flamme" } else { "yeux" };
        let fait = |oeil: bool| (0..N * N * N).map(|i| {
            let c = [i / (N * N), i / N % N, i % N].map(|v| v as f32 / (N - 1) as f32);
            let h = tsv(c);
            // dans l'œil : blanc, pupille et reflet restent ; la fourrure qui dépasse est teinte comme le reste (Ink : même gris que le blanc, seule la forme de l'œil décide)
            let garde = if !oeil { 0.0 } else if perso == "ink" { 1.0 } else { dans(h[1], [-0.1, 0.24], 0.06).max(dans(h[2], [-0.1, 0.12], 0.05)).max(zs.iter().find(|z| z.0.cle == iris).map_or(0.0, |z| z.0.poids(h))) };
            let mut o = c;
            if let Some(m) = m { let r = rampe(m, lum(c).max(h[2] * 0.62)); o = std::array::from_fn(|k| c[k] + (r[k] - c[k]) * (1.0 - garde)) }
            for (z, v) in &zs {
                let Some(v) = v else { continue };
                let p = z.poids(h) * if z.cle == iris { 1.0 } else { 1.0 - garde };
                if p > 0.0 { let n = reteinte(c, z.c, *v); for k in 0..3 { o[k] += (n[k] - o[k]) * p } }
            }
            o
        }).collect();
        Some(Self { corps: fait(false), yeux: fait(true) })
    }
    /// `p` : bleu, vert, rouge, transparence (0..255), couleur déjà multipliée par la transparence ; `oeil` : 0 ailleurs, 1 dans l'œil
    pub fn teint(&self, p: &mut [f32; 4], oeil: f32) {
        if p[3] < 1.0 { return }
        if oeil <= 0.01 { self.lis(p, &self.corps) } else if oeil >= 0.99 { self.lis(p, &self.yeux) } else { let mut a = *p; self.lis(&mut a, &self.yeux); self.lis(p, &self.corps); for k in 0..3 { p[k] += (a[k] - p[k]) * oeil } }
    }
    fn lis(&self, p: &mut [f32; 4], t: &[[f32; 3]]) {
        let e = (N - 1) as f32 / p[3];
        let x = [p[2], p[1], p[0]].map(|v| (v * e).clamp(0.0, (N - 1) as f32 - 0.001));
        let (i, f) = (x.map(|v| v as usize), x.map(|v| v.fract()));
        let mut o = [0f32; 3];
        for k in 0..8 {
            let (a, b, c) = (k >> 2 & 1, k >> 1 & 1, k & 1);
            let w = (if a == 1 { f[0] } else { 1.0 - f[0] }) * (if b == 1 { f[1] } else { 1.0 - f[1] }) * (if c == 1 { f[2] } else { 1.0 - f[2] });
            let q = &t[((i[0] + a) * N + i[1] + b) * N + i[2] + c];
            for j in 0..3 { o[j] += q[j] * w }
        }
        (p[0], p[1], p[2]) = (o[2] * p[3], o[1] * p[3], o[0] * p[3]);
    }
}

#[cfg(test)]
mod essais {
    use super::*;
    fn skin(m: &str, z: &[(&str, &str)]) -> Skin { Skin { matiere: m.into(), zones: z.iter().map(|(a, b)| (a.to_string(), b.to_string())).collect() } }
    fn passe(p: &Palette, c: u32, oeil: bool) -> [u8; 3] { let r = rvb(c); let mut x = [r[2] * 255.0, r[1] * 255.0, r[0] * 255.0, 255.0]; p.teint(&mut x, oeil as u32 as f32); [x[2], x[1], x[0]].map(|v| v.round() as u8) }
    #[test]
    fn seule_la_zone_choisie_change() {
        assert!(Palette::new("evan", &Skin::default()).is_none() && skin("rien", &[("fourrure", "rouge")]).vide());
        let p = Palette::new("evan", &skin("", &[("fourrure", "#ffd21f")])).unwrap();
        let [r, v, b] = passe(&p, 0x2350C4, false); assert!(r > 240 && (190..225).contains(&v) && b < 60, "{r} {v} {b}");
        let pres = |a: [u8; 3], c: u32| [16, 8, 0].iter().zip(a).all(|(s, x)| ((c >> s & 255) as i32 - x as i32).abs() < 9);
        for c in [0xE8E8EE, 0xA8202C, 0xD9A488, 0x2FA24A] { assert!(pres(passe(&p, c, false), c), "{c:x}") }
        // l'ombre reste une ombre
        let s = passe(&p, 0x122860, false); assert!(s[0] < 170 && s[0] > s[2]);
        let g = Palette::new("evan", &skin("", &[("gants", "#ff0000")])).unwrap();
        assert!(passe(&g, 0xC9C9D2, false)[1] < 60); assert!(pres(passe(&g, 0xE0E0E6, true), 0xE0E0E6), "le blanc de l'œil reste blanc");
        assert_ne!(skin("or", &[]).signe(), skin("glace", &[]).signe());
    }
}

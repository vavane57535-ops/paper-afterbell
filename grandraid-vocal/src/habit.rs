//! Ce qu'on met autour d'un perso : cadre en relief (il en sort par le haut, le bas passe devant lui), flammes, aura, éclairs, objets qui volent, couronne.
//! Tout est calculé au processeur sur la petite image du perso : rien pour la carte graphique.

use crate::{film::{poids, range, Px}, perso::Cadrage, skin::{couleur, Skin}};
use serde::{Deserialize, Serialize};
use voix::Etat;

#[derive(Serialize, Deserialize, Clone, Copy, Debug, PartialEq, Eq, Default)]
#[serde(rename_all = "lowercase")]
pub enum Quand { #[default] Toujours, Parle, Crie }

/// Tout ce qu'on a choisi pour l'allure de quelqu'un.
#[derive(Serialize, Deserialize, Clone, Debug, Default, PartialEq)]
#[serde(default)]
pub struct Tenue {
    pub skin: Skin,
    pub cadre: String, pub cadre_couleur: String,
    /// vide : celui du cadre ; « aucun » : on voit l'écran derrière ; sinon une couleur
    pub fond: String,
    pub effet: String, pub effet_couleur: String, pub quand: Quand,
    pub objets: String, pub coiffe: String,
}
impl Tenue {
    pub fn cadre(&self) -> Option<&'static Cadre> { cadres().iter().find(|c| c.cle == self.cadre) }
    /// faux : le perso est montré tel quel, rien à ajouter
    pub fn habille(&self) -> bool { self.cadre().is_some() || EFFETS.iter().any(|e| e.0 == self.effet) || OBJETS.iter().any(|e| e.0 == self.objets) || COIFFES.iter().any(|e| e.0 == self.coiffe) }
    /// Cadrage voulu, sinon celui de tout le monde ; en buste par défaut dans les cadres ronds, où les pieds ne tiennent pas.
    pub fn cadrage(&self, voulu: Option<Cadrage>, commun: Cadrage) -> Cadrage { voulu.unwrap_or(if matches!(self.cadre.as_str(), "anneau" | "hublot" | "coeur" | "cerisier") && commun == Cadrage::Entier { Cadrage::Buste } else { commun }) }
    /// pareil à l'œil, skin mis à part (il est déjà dans les images du perso)
    pub fn sans_skin(&self) -> Self { Self { skin: Skin::default(), ..self.clone() } }
}

pub const EFFETS: [(&str, &str, &str); 7] = [("flammes", "Flammes", "#ff7a1a"), ("aura", "Aura", "#ffd21f"), ("eclairs", "Éclairs", "#5fd0ff"), ("fumee", "Fumée", "#8a8f9c"), ("lueur", "Lueur", "#7f6bff"), ("etincelles", "Étincelles", "#ffb02e"), ("ombre", "Brume noire", "#1a0f2e")];
pub const OBJETS: [(&str, &str); 11] = [("coeur", "Cœurs"), ("etoile", "Étoiles"), ("anneau", "Anneaux"), ("gemme", "Gemmes"), ("petale", "Pétales"), ("feuille", "Feuilles"), ("flocon", "Neige"), ("bulle", "Bulles"), ("note", "Musique"), ("fleur", "Fleurs"), ("confetti", "Confettis")];
pub const COIFFES: [(&str, &str); 2] = [("couronne", "Couronne"), ("aureole", "Auréole")];

// ------------------------------------------------------------------------------------------------ images rangées dans l'exe
#[derive(Deserialize)]
struct FicheCadre { nom: String, libre: f32, pseudo: String, ouverture: [f32; 4], plaque: [f32; 4] }
pub struct Cadre { pub cle: &'static str, pub image: &'static [u8], f: FicheCadre }
impl Cadre { pub fn nom(&self) -> &str { &self.f.nom } }
pub fn cadres() -> &'static [Cadre] {
    static C: std::sync::OnceLock<Vec<Cadre>> = std::sync::OnceLock::new();
    C.get_or_init(|| crate::perso::CADRES.iter().filter_map(|(c, f, i)| Some(Cadre { cle: c, image: i, f: serde_json::from_slice(f).ok()? })).collect())
}
/// Taille d'un cadre : 4,8 × 6 unités ; dans le fichier, quatre images l'une sous l'autre (éteint, allumé, tour seul, ouverture).
const TOUR: [f32; 2] = [4.8, 6.0];
fn lit_webp(o: &[u8]) -> Option<(usize, usize, Vec<Px>)> {
    let mut d = image_webp::WebPDecoder::new(std::io::Cursor::new(o)).ok()?;
    let (l, h) = d.dimensions();
    let mut t = vec![0; d.output_buffer_size()?];
    d.read_image(&mut t).ok()?;
    let n = if d.has_alpha() { 4 } else { 3 };
    let px = t.chunks_exact(n).map(|c| { let a = if n == 4 { c[3] as f32 } else { 255.0 }; let k = a / 255.0; [c[2] as f32 * k, c[1] as f32 * k, c[0] as f32 * k, a] }).collect();
    Some((l as usize, h as usize, px))
}
/// Met un morceau d'image à une autre taille.
fn taille(s: &[Px], ls: usize, [x0, y0, lz, hz]: [usize; 4], l: usize, h: usize) -> Vec<Px> {
    let (wx, wy) = (poids(0.0, lz, lz as f32 / l as f32, l), poids(0.0, hz, hz as f32 / h as f32, h));
    let lignes: Vec<Px> = (0..hz).flat_map(|y| { let r = &s[(y0 + y) * ls + x0..][..lz]; wx.iter().map(move |(a, w)| { let mut o = [0f32; 4]; for (c, p) in r[*a..].iter().zip(w) { for k in 0..4 { o[k] += c[k] * p } } o }) }).collect();
    let mut d = vec![[0f32; 4]; l * h];
    for (y, (a, w)) in wy.iter().enumerate() { for (j, p) in w.iter().enumerate() { for (o, s) in d[y * l..][..l].iter_mut().zip(&lignes[(a + j) * l..][..l]) { for k in 0..4 { o[k] += s[k] * p } } } }
    d
}

// ------------------------------------------------------------------------------------------------ mélanges (couleurs déjà multipliées par la transparence)
#[inline(always)]
fn fois(c: u32, k: u32) -> u32 { ((c & 0xFF00FF) * k >> 8 & 0xFF00FF) | ((c >> 8 & 0xFF00FF) * k & 0xFF00FF00) }
#[inline(always)]
fn par_dessus(d: &mut u32, s: u32) { let a = s >> 24; if a == 255 { *d = s } else if s != 0 { *d = s + fois(*d, 256 - a) } }
/// k : 0..256
#[inline(always)]
fn entre(a: u32, b: u32, k: u32) -> u32 { fois(a, 256 - k).wrapping_add(fois(b, k)) }
fn doux(x: f32) -> f32 { let x = x.clamp(0.0, 1.0); x * x * (3.0 - 2.0 * x) }

struct Alea(u32);
impl Alea {
    fn n(&mut self) -> f32 { self.0 ^= self.0 << 13; self.0 ^= self.0 >> 17; self.0 ^= self.0 << 5; (self.0 >> 8) as f32 / 16777216.0 }
    fn e(&mut self, a: f32, b: f32) -> f32 { a + (b - a) * self.n() }
}

// ------------------------------------------------------------------------------------------------ cadre
struct Tour { ou: [i32; 2], l: usize, h: usize, eteint: Vec<u32>, allume: Vec<u32>, tour: Vec<u8>, trou: Vec<u8>, niveau: u32, fond: Vec<u32>, devant: Vec<u32> }
impl Tour {
    fn new(c: &Cadre, t: &Tenue, u: f32, ou: [i32; 2]) -> Option<Self> {
        let (ls, hs, s) = lit_webp(c.image)?;
        let q = hs / 4;
        let (l, h) = ((TOUR[0] * u).round() as usize, (TOUR[1] * u).round() as usize);
        let [eteint, allume, tour, trou] = [0, 1, 2, 3].map(|k| taille(&s, ls, [0, k * q, ls, q], l, h));
        // tout en haut, le tour passe derrière le perso ; en bas, devant
        let mi = (3.0 - (c.f.ouverture[1] + c.f.ouverture[3]) / 2.0 - 0.25) * u;
        let bas = |y: usize| doux((y as f32 - mi) / (0.5 * u) + 0.5);
        let teinte = couleur(&t.cadre_couleur);
        let fond = couleur(&t.fond);
        let peint = |v: &[Px], vif: f32| -> Vec<u32> { v.iter().enumerate().map(|(i, p)| {
            let (mut p, tr) = (*p, tour[i][3] / 255.0);
            if let Some(c) = teinte { if p[3] > 1.0 && tr > 0.0 {
                let l = (p[2] * 0.3 + p[1] * 0.59 + p[0] * 0.11) / p[3];
                for (k, c) in [c[2], c[1], c[0]].into_iter().enumerate() { let n = if l < 0.5 { c * l * 2.0 } else { c + (1.0 - c) * (l * 2.0 - 1.0) }; p[k] += (n * p[3] - p[k]) * tr * 0.88 }
            } }
            if t.fond == "aucun" { p = p.map(|v| v * tr) }
            else if let Some(c) = fond { let y = (i / l) as f32 / h as f32; let k = (1.15 - 0.55 * y) * (0.9 + 0.1 * vif); for (k2, c) in [c[2], c[1], c[0]].into_iter().enumerate() { let n = (c * k).min(1.0) * p[3]; p[k2] += (n - p[k2]) * (1.0 - tr) } }
            range(&p)
        }).collect() };
        Some(Self {
            ou, l, h, eteint: peint(&eteint, 0.0), allume: peint(&allume, 1.0), niveau: u32::MAX, fond: vec![], devant: vec![],
            tour: tour.iter().enumerate().map(|(i, p)| (p[3] * bas(i / l)) as u8).collect(),
            trou: trou.iter().enumerate().map(|(i, p)| { let k = 1.0 - bas(i / l); (p[3] + (255.0 - p[3]) * k) as u8 }).collect(),
        })
    }
    /// Éclairage du cadre, de 0 à 16 : on ne refait le mélange que s'il change.
    fn eclaire(&mut self, n: u32) -> bool {
        if n == self.niveau { return false }
        self.niveau = n;
        self.fond = self.eteint.iter().zip(&self.allume).map(|(a, b)| entre(*a, *b, n * 16)).collect();
        self.devant = self.fond.iter().zip(&self.tour).map(|(c, a)| if *a == 0 { 0 } else { let t = (*c >> 24).max(1); let a = (*a as u32).min(t); if a == t { *c } else { fois(*c, a * 256 / t) } }).collect();
        true
    }
}

// ------------------------------------------------------------------------------------------------ feu, aura, fumée : une petite simulation de chaleur qui monte
struct Feu { pas: f32, l: usize, h: usize, chaud: Vec<f32>, neuf: Vec<f32>, corps: Vec<f32>, flou: Vec<f32>, bruit: Vec<f32>, t: f32, sorte: Sorte, rampe: Vec<u32> }
#[derive(Clone, Copy, PartialEq)]
enum Sorte { Flammes, Aura, Fumee, Lueur, Ombre }
const NB: usize = 128;
fn bruit() -> Vec<f32> {
    // bruit doux qui se répète : trois échelles de points au hasard, lissés
    let mut a = Alea(0x1234_5678);
    let mut o = vec![0f32; NB * NB];
    for (n, f) in [(8usize, 0.5f32), (16, 0.32), (32, 0.18)] {
        let g: Vec<f32> = (0..n * n).map(|_| a.n()).collect();
        for y in 0..NB { for x in 0..NB {
            let (u, v) = (x as f32 * n as f32 / NB as f32, y as f32 * n as f32 / NB as f32);
            let (i, j, fu, fv) = (u as usize, v as usize, doux(u.fract()), doux(v.fract()));
            let q = |i: usize, j: usize| g[j % n * n + i % n];
            o[y * NB + x] += f * ((q(i, j) * (1.0 - fu) + q(i + 1, j) * fu) * (1.0 - fv) + (q(i, j + 1) * (1.0 - fu) + q(i + 1, j + 1) * fu) * fv);
        } }
    }
    o
}
fn rampe(s: Sorte, c: [f32; 3]) -> Vec<u32> {
    let m = |a: [f32; 3], b: [f32; 3], k: f32| -> [f32; 3] { std::array::from_fn(|i| a[i] + (b[i] - a[i]) * k) };
    // le cœur est plus clair et tire vers le jaune pour un feu chaud, vers le blanc sinon
    let chaud = c[0] > 0.75 && c[2] < 0.35;
    let (braise, vif) = (if chaud { [c[0] * 0.78, c[1] * 0.28, c[2] * 0.3] } else { c.map(|v| v * 0.5) }, if chaud { [1.0, 0.9, 0.42] } else { m(c, [1.0; 3], 0.62) });
    (0..256).map(|i| {
        let x = i as f32 / 255.0;
        let (q, a) = match s {
            Sorte::Flammes => (if x < 0.42 { m(braise, c, doux((x - 0.1) / 0.32)) } else if x < 0.74 { m(c, vif, doux((x - 0.42) / 0.32)) } else { m(vif, [1.0, 1.0, 0.92], doux((x - 0.74) / 0.26) * 0.8) }, doux((x - 0.13) / 0.16) * (0.82 + 0.18 * x)),
            Sorte::Aura => (if x < 0.35 { m(c, m(c, [1.0; 3], 0.22), x / 0.35) } else { m(m(c, [1.0; 3], 0.22), [1.0; 3], doux((x - 0.35) / 0.5) * 0.9) }, doux((x - 0.08) / 0.3) * (0.42 + 0.48 * x)),
            Sorte::Fumee => (m(c.map(|v| v * 0.55), m(c, [1.0; 3], 0.35), x), doux((x - 0.04) / 0.5) * 0.82),
            Sorte::Ombre => (m([0.0; 3], c, doux(x * 1.3 - 0.3) * 0.9), doux((x - 0.08) / 0.5) * 0.9),
            Sorte::Lueur => (m(c, [1.0; 3], doux((x - 0.6) / 0.4) * 0.5), x.powf(1.25) * 0.95),
        };
        range(&[q[2] * a * 255.0, q[1] * a * 255.0, q[0] * a * 255.0, a * 255.0])
    }).collect()
}
impl Feu {
    fn new(s: Sorte, c: [f32; 3], l: usize, h: usize, k: f32) -> Self {
        let pas = (k / 100.0).max(1.5);
        let (gl, gh) = ((l as f32 / pas).ceil() as usize + 1, (h as f32 / pas).ceil() as usize + 1);
        Self { pas, l: gl, h: gh, chaud: vec![0.0; gl * gh], neuf: vec![0.0; gl * gh], corps: vec![0.0; gl * gh], flou: vec![0.0; gl * gh], bruit: bruit(), t: 0.0, sorte: s, rampe: rampe(s, c) }
    }
    /// Silhouette du perso sur la petite grille.
    fn silhouette(&mut self, px: &[u32], lp: usize, hp: usize, ou: [i32; 2], trou: Option<(&[u8], [i32; 2], usize, usize)>) {
        for (i, c) in self.corps.iter_mut().enumerate() {
            let (x, y) = (((i % self.l) as f32 * self.pas) as i32, ((i / self.l) as f32 * self.pas) as i32);
            let (u, v) = (x - ou[0], y - ou[1]);
            let a = if u >= 0 && v >= 0 && (u as usize) < lp && (v as usize) < hp { (px[v as usize * lp + u as usize] >> 24) as f32 / 255.0 } else { 0.0 };
            *c = match trou { Some((m, o, l, h)) if a > 0.0 => { let (u, v) = (x - o[0], y - o[1]); if u >= 0 && v >= 0 && (u as usize) < l && (v as usize) < h { a * m[v as usize * l + u as usize] as f32 / 255.0 } else { a } } _ => a };
        }
    }
    /// Un trentième de seconde de feu. `force` : 0 éteint, 1 quand il parle, 1,6 quand il crie.
    fn avance(&mut self, force: f32) {
        self.t += 1.0;
        let (l, h) = (self.l, self.h);
        if self.sorte == Sorte::Lueur {
            self.flou.copy_from_slice(&self.corps);
            let r = 5;
            for _ in 0..2 { lisse(&mut self.flou, &mut self.neuf, l, h, r) }
            let k = force * (1.5 + 0.12 * (self.t * 0.11).sin());
            for (c, f) in self.chaud.iter_mut().zip(&self.flou) { *c = (f * k).min(1.0) }
            return;
        }
        // (montée, remous, refroidissement, part gardée, vitesse du bruit, échelle du bruit en x et y)
        let (monte, remous, froid, garde, vb, ex, ey) = match self.sorte { Sorte::Flammes => (1.9, 1.5, 0.021, 0.972, 2.3, 2.6, 1.5), Sorte::Aura => (3.1, 0.7, 0.026, 0.975, 4.6, 4.2, 0.8), Sorte::Ombre => (1.2, 1.7, 0.012, 0.975, 1.5, 2.0, 1.4), _ => (1.0, 1.1, 0.0028, 0.99, 0.8, 1.6, 1.3) };
        let (monte, froid) = (monte * (0.72 + 0.34 * force), froid / (0.55 + 0.5 * force));
        let b = |x: f32, y: f32| -> f32 { let (i, j) = (x.floor(), y.floor()); let (fx, fy) = (x - i, y - j); let (i, j) = (i as i32 as usize % NB, j as i32 as usize % NB); let (i2, j2) = ((i + 1) % NB, (j + 1) % NB); (self.bruit[j * NB + i] * (1.0 - fx) + self.bruit[j * NB + i2] * fx) * (1.0 - fy) + (self.bruit[j2 * NB + i] * (1.0 - fx) + self.bruit[j2 * NB + i2] * fx) * fy };
        for y in 0..h { for x in 0..l {
            let (fx, fy) = (x as f32, y as f32);
            let n = b(fx * ex + self.t * 0.37 + 900.0, fy * ey + self.t * vb) - 0.5;
            let n2 = b(fx * ex * 0.5 + 300.0, fy * ey * 0.5 + self.t * vb * 0.55 + 77.0) - 0.5;
            let (u, v) = ((fx + (n * 1.4 + n2 * 1.8) * remous).clamp(0.0, l as f32 - 1.001), fy + monte * (0.8 + 0.9 * n2 + 0.4 * n));
            let mut c = 0.0;
            if v < h as f32 - 1.001 {
                let v = v.max(0.0);
                let (i, j, fu, fv) = (u as usize, v as usize, u.fract(), v.fract());
                let k = j * l + i;
                c = (self.chaud[k] * (1.0 - fu) + self.chaud[k + 1] * fu) * (1.0 - fv) + (self.chaud[k + l] * (1.0 - fu) + self.chaud[k + l + 1] * fu) * fv;
                c = (c * garde - froid * (1.0 + 1.6 * (n + 0.5))).max(0.0);
            }
            // le perso nourrit le feu, par paquets
            let s = self.corps[y * l + x];
            if s > 0.3 { let p = (0.52 + 0.95 * (n + n2 * 0.6 + 0.12)) * force.min(1.35); c = c.max((s * p).clamp(0.0, 1.0)) }
            self.neuf[y * l + x] = c;
        } }
        std::mem::swap(&mut self.chaud, &mut self.neuf);
        // déborde un peu sur les côtés : on voit le feu tout autour, pas seulement au-dessus
        if self.sorte != Sorte::Aura || self.t as u32 % 2 == 0 { self.flou.copy_from_slice(&self.chaud); lisse(&mut self.flou, &mut self.neuf, l, h, 1); for (c, f) in self.chaud.iter_mut().zip(&self.flou) { *c = c.max(f * 0.985) } }
    }
    /// Pose la chaleur, colorée, dans `d` (l × h), entre les lignes y0 et y1 ; `part` : transparence 0..256 selon la ligne.
    fn pose(&self, d: &mut [u32], l: usize, h: usize, trou: Option<(&[u8], [i32; 2], usize, usize)>, part: impl Fn(usize) -> u32) {
        for y in 0..h {
            let p = part(y);
            if p == 0 { continue }
            let v = y as f32 / self.pas;
            let (j, fv) = ((v as usize).min(self.h - 2), v.fract());
            let (a, b) = (&self.chaud[j * self.l..][..self.l], &self.chaud[(j + 1) * self.l..][..self.l]);
            // rien sur cette ligne
            if a.iter().chain(b).all(|c| *c < 0.04) { continue }
            let m = trou.and_then(|(m, o, lt, ht)| { let w = y as i32 - o[1]; (w >= 0 && (w as usize) < ht).then(|| (&m[w as usize * lt..][..lt], o[0])) });
            for (x, d) in d[y * l..][..l].iter_mut().enumerate() {
                let u = x as f32 / self.pas;
                let (i, fu) = ((u as usize).min(self.l - 2), u.fract());
                let c = (a[i] * (1.0 - fu) + a[i + 1] * fu) * (1.0 - fv) + (b[i] * (1.0 - fu) + b[i + 1] * fu) * fv;
                if c < 0.04 { continue }
                let mut s = self.rampe[((c * 255.0) as usize).min(255)];
                if p < 256 { s = fois(s, p) }
                if let Some((m, o)) = m { let w = x as i32 - o; let k = if w >= 0 && (w as usize) < m.len() { m[w as usize] as u32 } else { 255 }; if k < 255 { s = fois(s, k) } }
                par_dessus(d, s);
            }
        }
    }
    fn eteint(&self) -> bool { self.chaud.iter().all(|c| *c < 0.05) }
}
/// Flou carré rapide (somme glissante), en largeur puis en hauteur.
fn lisse(v: &mut [f32], t: &mut [f32], l: usize, h: usize, r: usize) {
    let k = 1.0 / (2 * r + 1) as f32;
    for y in 0..h { let (s, d) = (&v[y * l..][..l], &mut t[y * l..][..l]); let mut a = s[..r.min(l)].iter().sum::<f32>(); for x in 0..l { if x + r < l { a += s[x + r] } if x > r { a -= s[x - r - 1] } d[x] = a * k } }
    for x in 0..l { let mut a: f32 = (0..r.min(h)).map(|y| t[y * l + x]).sum(); for y in 0..h { if y + r < h { a += t[(y + r) * l + x] } if y > r { a -= t[(y - r - 1) * l + x] } v[y * l + x] = a * k } }
}

// ------------------------------------------------------------------------------------------------ éclairs et étincelles
/// Trait lumineux : cœur blanc, halo de couleur.
fn trait_lumineux(d: &mut [u32], l: usize, h: usize, a: [f32; 2], b: [f32; 2], r: f32, halo: f32, c: [f32; 3], k: f32) {
    let (x0, x1) = ((a[0].min(b[0]) - halo).max(0.0) as usize, ((a[0].max(b[0]) + halo + 1.0).max(0.0) as usize).min(l));
    let (y0, y1) = ((a[1].min(b[1]) - halo).max(0.0) as usize, ((a[1].max(b[1]) + halo + 1.0).max(0.0) as usize).min(h));
    let (vx, vy) = (b[0] - a[0], b[1] - a[1]);
    let n = (vx * vx + vy * vy).max(1e-6);
    for y in y0..y1 { for x in x0..x1 {
        let (px, py) = (x as f32 - a[0], y as f32 - a[1]);
        let t = ((px * vx + py * vy) / n).clamp(0.0, 1.0);
        let e = ((px - t * vx).powi(2) + (py - t * vy).powi(2)).sqrt();
        if e >= halo { continue }
        let (q, g) = ((r + 0.7 - e).clamp(0.0, 1.0), (1.0 - e / halo).powi(2) * 0.55);
        let al = (q + g * (1.0 - q)) * k;
        if al < 0.01 { continue }
        let m = |i: usize| (c[i] + (1.0 - c[i]) * q * 0.9) * al * 255.0;
        par_dessus(&mut d[y * l + x], range(&[m(2), m(1), m(0), al * 255.0]));
    } }
}
struct Eclair { pts: Vec<[f32; 2]>, r: f32, mort: f32, vie: f32, derriere: bool }
struct Etincelle { p: [f32; 2], v: [f32; 2], r: f32, age: f32, vie: f32 }

// ------------------------------------------------------------------------------------------------ objets
struct Sprites { l: usize, h: usize, images: Vec<Vec<u32>> }
impl Sprites {
    fn new(cle: &str, tailles: &[f32], teintes: &[[f32; 3]]) -> Option<Vec<Self>> {
        if cle == "confetti" {
            let t = [0xFF4D6D, 0xFFD02E, 0x35D07F, 0x3FA8FF, 0xB06BFF, 0xFF8A2E].map(crate::skin::rvb);
            return Some(t.iter().flat_map(|c| tailles.iter().map(move |k| { let n = (k * 0.62).max(4.0) as usize; Self { l: n, h: n, images: (0..24).map(|i| { let a = i as f32 / 24.0 * std::f32::consts::TAU; let (w, hh) = ((a.cos().abs() * 0.5).max(0.07), 0.3); let (co, si) = ((a * 0.5 + 0.6).cos(), (a * 0.5 + 0.6).sin()); (0..n * n).map(|p| { let (x, y) = (((p % n) as f32 + 0.5) / n as f32 - 0.5, ((p / n) as f32 + 0.5) / n as f32 - 0.5); let (u, v) = (x * co + y * si, y * co - x * si); let m = ((w * 0.9 - u.abs()) * n as f32 + 0.5).clamp(0.0, 1.0) * ((hh - v.abs()) * n as f32 + 0.5).clamp(0.0, 1.0); let e = if a.cos() > 0.0 { 1.0 } else { 0.72 }; range(&[c[2] * e * m * 255.0, c[1] * e * m * 255.0, c[0] * e * m * 255.0, m * 255.0]) }).collect() }).collect() } })).collect());
        }
        let (_, _, o) = crate::perso::VOLANTS.iter().find(|v| v.0 == cle).map(|v| ((), (), v.1))?;
        let (ls, hs, s) = lit_webp(o)?;
        let n = ls / 24;
        let teintes: Vec<Option<[f32; 3]>> = if teintes.is_empty() { vec![None] } else { teintes.iter().map(|t| Some(*t)).collect() };
        Some(teintes.iter().flat_map(|c| tailles.iter().map(|k| {
            let (l, h) = ((*k).max(6.0) as usize, (k * hs as f32 / n as f32).max(4.0) as usize);
            Self { l, h, images: (0..24).map(|i| taille(&s, ls, [i * n, 0, n, hs], l, h).iter().map(|p| range(&c.map_or(*p, |c| { let b = 1.35; [(p[0] * c[2] * b).min(p[3]), (p[1] * c[1] * b).min(p[3]), (p[2] * c[0] * b).min(p[3]), p[3]] }))).collect()).collect() }
        }).collect::<Vec<_>>()).collect())
    }
    fn pose(&self, d: &mut [u32], l: usize, h: usize, i: usize, x: f32, y: f32, k: f32) {
        let (x0, y0, k) = ((x - self.l as f32 / 2.0).round() as i32, (y - self.h as f32 / 2.0).round() as i32, (k.clamp(0.0, 1.0) * 256.0) as u32);
        if k == 0 { return }
        let im = &self.images[i % self.images.len()];
        for j in 0..self.h as i32 {
            let v = y0 + j;
            if v < 0 || v >= h as i32 { continue }
            let (a, b) = ((-x0).clamp(0, self.l as i32), (l as i32 - x0).clamp(0, self.l as i32));
            if a >= b { return }
            let s = &im[j as usize * self.l..][a as usize..b as usize];
            for (d, s) in d[v as usize * l + (x0 + a) as usize..][..s.len()].iter_mut().zip(s) { if *s != 0 { par_dessus(d, if k < 256 { fois(*s, k) } else { *s }) } }
        }
    }
}
#[derive(Clone, Copy, PartialEq)]
enum Vol { Monte, Tombe, Tourne }
struct Objet { p: [f32; 2], v: [f32; 2], phase: f32, tour: f32, q: usize, age: f32, vie: f32, devant: bool }

// ------------------------------------------------------------------------------------------------ l'ensemble
pub struct Habit {
    pub l: usize, pub h: usize,
    /// point posé sur l'écran (milieu du bas) et taille de l'ensemble, pour le placer et l'attraper
    pub ancre: [i32; 2], pub corps: [i32; 2],
    /// où écrire le pseudo sur le cadre : milieu, largeur, hauteur, couleur
    pub plaque: Option<([i32; 2], [i32; 2], [f32; 3])>,
    ou: [i32; 2], lp: usize, hp: usize, k: f32, pieds: [f32; 2], haut: f32,
    tour: Option<Tour>, feu: Option<Feu>, eclairs: Option<(Vec<Eclair>, [f32; 3], f32)>, etincelles: Option<(Vec<Etincelle>, [f32; 3])>,
    vol: Option<(Vec<Sprites>, Vec<Objet>, Vol)>, coiffe: Option<(Sprites, [f32; 2], [f32; 2])>, ombre: Option<Feu>,
    quand: Quand, lueur: f32, force: f32, age: f32, alea: Alea, crie: bool, pub nom: Option<(usize, usize, Vec<u32>)>,
}
/// Le perso à habiller : taille de son image, milieu des pieds, largeur et hauteur du corps.
#[derive(Clone, Copy, Debug)]
pub struct Gabarit { pub l: usize, pub h: usize, pub ancre: [i32; 2], pub corps: [i32; 2], pub hauteur: u32 }

impl Habit {
    pub fn new(t: &Tenue, g: Gabarit, graine: u32) -> Option<Self> {
        if !t.habille() { return None }
        let k = g.hauteur as f32;
        let sorte = match t.effet.as_str() { "flammes" => Some(Sorte::Flammes), "aura" => Some(Sorte::Aura), "fumee" => Some(Sorte::Fumee), "lueur" => Some(Sorte::Lueur), "ombre" => Some(Sorte::Ombre), _ => None };
        let teinte = couleur(&t.effet_couleur).or_else(|| EFFETS.iter().find(|e| e.0 == t.effet).and_then(|e| couleur(e.2))).unwrap_or([1.0; 3]);
        let coiffe = COIFFES.iter().any(|c| c.0 == t.coiffe);
        // place autour : gauche et droite, haut, bas
        let mut m = match sorte { Some(Sorte::Flammes) => [0.16, 0.34, 0.03], Some(Sorte::Aura) => [0.14, 0.4, 0.03], Some(Sorte::Fumee | Sorte::Ombre) => [0.22, 0.36, 0.05], Some(Sorte::Lueur) => [0.12, 0.12, 0.1], None if t.effet == "eclairs" => [0.14, 0.14, 0.05], None if t.effet == "etincelles" => [0.16, 0.3, 0.03], _ => [0.0f32; 3] };
        if coiffe { m[1] = m[1].max(0.2) }
        let vol = (OBJETS.iter().any(|o| o.0 == t.objets)).then(|| match t.objets.as_str() { "petale" | "feuille" | "flocon" | "confetti" => Vol::Tombe, "anneau" | "gemme" | "etoile" => Vol::Tourne, _ => Vol::Monte });
        if let Some(v) = vol { m[0] = m[0].max(0.16); m[1] = m[1].max(if v == Vol::Tourne { 0.06 } else { 0.18 }); m[2] = m[2].max(0.03) }
        let marge = m.map(|v| (v * k).ceil());
        let (ax, ay) = (g.ancre[0] as f32, g.ancre[1] as f32);
        // le perso va de (gauche, haut) à (droite, bas) ; on agrandit d'autant qu'il faut
        let (mut x0, mut y0, mut x1, mut y1) = (-marge[0], -marge[1], g.l as f32 + marge[0], g.h as f32 + marge[2]);
        if vol.is_some() && t.cadre().is_none() { (x0, x1) = (x0.min(ax - 0.6 * k), x1.max(ax + 0.6 * k)) }
        let corps_h = (g.corps[1] as f32).min(ay.max(1.0));
        let mut cadre = None;
        if let Some(c) = t.cadre() {
            let o = c.f.ouverture;
            let u = corps_h / (o[3] - o[1] + c.f.libre);
            // milieu de l'ouverture sous les pieds, bas de l'ouverture juste sous lui
            let (cx, cy) = (ax - ((o[0] + o[2]) / 2.0 + TOUR[0] / 2.0) * u, ay - (TOUR[1] / 2.0 - o[1]) * u - 0.03 * u);
            let n = |v: f32| v.floor();
            let autour = if vol.is_some() { 0.09 * k } else { 0.0 };
            (x0, y0, x1, y1) = (n(cx - autour).min(0.0), n(cy).min(y0 * 0.7).min(0.0), (cx + TOUR[0] * u + autour).ceil().max(g.l as f32), (cy + TOUR[1] * u).ceil().max(ay));
            cadre = Some((c, u, [cx - x0, cy - y0]));
        }
        let (l, h) = ((x1 - x0) as usize, (y1 - y0) as usize);
        let ou = [(-x0).round() as i32, (-y0).round() as i32];
        let pieds = [ax - x0, ay - y0];
        let tour = match cadre { Some((c, u, p)) => Some(Tour::new(c, t, u, p.map(|v| v.round() as i32))?), None => None };
        let (ancre, corps, plaque) = match (&tour, cadre) {
            (Some(tr), Some((c, u, p))) => {
                let q = c.f.plaque;
                ([tr.ou[0] + tr.l as i32 / 2, tr.ou[1] + tr.h as i32], [tr.l as i32, tr.h as i32], Some(([(p[0] + (q[0] + TOUR[0] / 2.0) * u) as i32, (p[1] + (TOUR[1] / 2.0 - q[1]) * u) as i32], [(q[2] * u) as i32, (q[3] * u) as i32], couleur(&c.f.pseudo).unwrap_or([1.0; 3]))))
            }
            _ => ([pieds[0] as i32, pieds[1] as i32], g.corps, None),
        };
        let ombre = tour.as_ref().filter(|_| t.fond != "aucun").map(|_| Feu::new(Sorte::Lueur, [0.0; 3], l, h, k * 1.6));
        let vol = vol.and_then(|v| {
            let s = k * match t.objets.as_str() { "petale" | "confetti" => 0.075, "flocon" => 0.065, "feuille" => 0.1, "anneau" | "note" => 0.13, _ => 0.11 };
            let g = [0x2ECC71, 0xFF3355, 0x3D7BFF, 0xFFD21F, 0xE8ECFF, 0xB04DFF, 0x35E0E0].map(crate::skin::rvb);
            Some((Sprites::new(&t.objets, &[s * 0.72, s, s * 1.3], if t.objets == "gemme" { &g } else { &[] })?, vec![], v))
        });
        let coiffe = coiffe.then(|| Sprites::new(&t.coiffe, &[k * if t.coiffe == "couronne" { 0.25 } else { 0.27 }], &[])).flatten().and_then(|mut s| s.pop()).map(|s| (s, [f32::NAN; 2], [0.0; 2]));
        Some(Self {
            l, h, ancre, corps, plaque, ou, lp: g.l, hp: g.h, k, pieds, haut: pieds[1] - corps_h, tour, ombre,
            feu: sorte.map(|s| Feu::new(s, teinte, l, h, k)), eclairs: (t.effet == "eclairs").then(|| (vec![], teinte, 0.0)), etincelles: (t.effet == "etincelles").then(|| (vec![], teinte)),
            vol, coiffe, quand: t.quand, lueur: 0.0, force: 0.0, age: 0.0, alea: Alea(graine.wrapping_mul(2654435761) | 1), crie: false, nom: None,
        })
    }
    /// Quelque chose bouge tout seul (même quand le perso ne bouge pas) ?
    pub fn vit(&self) -> bool { self.vol.is_some() || self.coiffe.is_some() || ((self.feu.is_some() || self.eclairs.is_some() || self.etincelles.is_some()) && (self.force > 0.01 || self.quand == Quand::Toujours || self.feu.as_ref().is_some_and(|f| !f.eteint()) || self.etincelles.as_ref().is_some_and(|e| !e.0.is_empty()))) || self.lueur > 0.03 }
    /// Avance de `n` trentièmes de seconde, et dessine tout dans `d` (l × h). `px` : l'image du perso ; `tete` : le point entre ses yeux, `sommet` : du point entre les yeux au-dessus de la tête.
    pub fn compose(&mut self, px: &[u32], n: u32, etat: Etat, ouverture: f32, decale: [f32; 2], tete: Option<([f32; 2], [f32; 2])>, d: &mut [u32]) {
        let (l, h) = (self.l, self.h);
        let ou = [self.ou[0] + decale[0].round() as i32, self.ou[1] + decale[1].round() as i32];
        let voix = match etat { Etat::Silence => 0.0, Etat::Parle => 0.45 + 0.55 * ouverture.clamp(0.0, 1.0), Etat::Crie => 1.0 };
        let voulu = match (self.quand, etat) { (_, Etat::Crie) => 1.6, (Quand::Crie, _) => 0.0, (_, Etat::Parle) => 1.0, (Quand::Toujours, _) => 0.62, _ => 0.0 };
        let cri = etat == Etat::Crie && !self.crie;
        self.crie = etat == Etat::Crie;
        for _ in 0..n { self.lueur += (voix - self.lueur) * if voix > self.lueur { 0.45 } else { 0.1 }; self.force += (voulu - self.force) * if voulu > self.force { 0.3 } else { 0.09 }; self.age += 1.0 }
        if self.force < 0.01 { self.force = 0.0 }

        // 1. le fond et le cadre
        d.fill(0);
        let trou = self.tour.as_mut().map(|t| { t.eclaire((self.lueur * 16.0).round().min(16.0) as u32); (t.ou, t.l, t.h) });
        if let (Some(t), Some((o, tl, th))) = (&self.tour, trou) { for y in 0..th { if let Some((a, b, s)) = coupe(o, tl, y, l, h) { d[a..a + b].copy_from_slice(&t.fond[y * tl + s..][..b]) } } }
        let trou = self.tour.as_ref().map(|t| (&t.trou[..], t.ou, t.l, t.h));
        // 2. son ombre sur le fond
        if let (Some(f), Some(t)) = (&mut self.ombre, &self.tour) {
            let e = (self.k * 0.022).round() as i32;
            f.silhouette(px, self.lp, self.hp, [ou[0] + e, ou[1] + e], trou);
            f.avance(0.5);
            for y in 0..h { for x in 0..l { let (u, v) = (x as i32 - t.ou[0], y as i32 - t.ou[1]); if u < 0 || v < 0 || u >= t.l as i32 || v >= t.h as i32 { continue }
                let (gx, gy) = (x as f32 / f.pas, y as f32 / f.pas); let (i, j, fu, fv) = (gx as usize, gy as usize, gx.fract(), gy.fract());
                let q = (j.min(f.h - 2)) * f.l + i.min(f.l - 2);
                let c = (f.chaud[q] * (1.0 - fu) + f.chaud[q + 1] * fu) * (1.0 - fv) + (f.chaud[q + f.l] * (1.0 - fu) + f.chaud[q + f.l + 1] * fu) * fv;
                if c > 0.02 { let p = &mut d[y * l + x]; let a = *p & 0xFF000000; *p = fois(*p, 256 - (c * 128.0) as u32) & 0xFFFFFF | a }
            } }
        }
        // 3. ce qui est derrière lui
        if let Some(f) = &mut self.feu {
            f.silhouette(px, self.lp, self.hp, ou, trou);
            for _ in 0..n.min(3) { f.avance(self.force) }
            f.pose(d, l, h, trou, |_| 256);
        }
        self.foudre(px, ou, n, cri);
        self.braises(n, cri);
        self.envole(n, cri, etat != Etat::Silence);
        let trou = self.tour.as_ref().map(|t| (&t.trou[..], t.ou, t.l, t.h));
        if let Some((e, c, _)) = &self.eclairs { for e in e.iter().filter(|e| e.derriere) { e.pose(d, l, h, *c, self.k) } }
        if let Some((s, v, _)) = &self.vol { for o in v.iter().filter(|o| !o.devant) { s[o.q].pose(d, l, h, (o.tour as i32).rem_euclid(24) as usize, o.p[0], o.p[1], o.voit()) } }
        // 4. lui
        for y in 0..self.hp {
            let Some((a, b, s)) = coupe(ou, self.lp, y, l, h) else { continue };
            let (dst, src) = (&mut d[a..a + b], &px[y * self.lp + s..][..b]);
            let m = trou.and_then(|(m, o, tl, th)| { let v = ou[1] + y as i32 - o[1]; (v >= 0 && v < th as i32).then(|| (&m[v as usize * tl..][..tl], ou[0] + s as i32 - o[0])) });
            match m {
                // sous le milieu du cadre, on ne le voit que par l'ouverture
                Some((m, x)) => for (i, (d, s)) in dst.iter_mut().zip(src).enumerate() { if *s != 0 { let u = x + i as i32; let k = if u >= 0 && (u as usize) < m.len() { m[u as usize] as u32 } else { m[0] as u32 }; par_dessus(d, if k == 255 { *s } else { fois(*s, k) }) } },
                None => for (d, s) in dst.iter_mut().zip(src) { if *s != 0 { if trou.is_some_and(|t| ou[1] + y as i32 >= t.1[1] + t.3 as i32) { continue } par_dessus(d, *s) } },
            }
        }
        // 5. ce qui est devant lui : un peu de feu aux pieds, des objets, des éclairs
        if let Some(f) = self.feu.as_ref().filter(|f| matches!(f.sorte, Sorte::Flammes | Sorte::Aura | Sorte::Fumee | Sorte::Ombre)) {
            let (bas, t) = (self.pieds[1], self.k * 0.3);
            f.pose(d, l, h, trou, |y| (doux((y as f32 - bas + t) / t) * if f.sorte == Sorte::Aura { 70.0 } else { 120.0 }) as u32);
        }
        if let Some((e, c, _)) = &self.eclairs { for e in e.iter().filter(|e| !e.derriere) { e.pose(d, l, h, *c, self.k) } }
        if let Some((v, c)) = &self.etincelles { for e in v { let q = 1.0 - e.age / e.vie; trait_lumineux(d, l, h, e.p, [e.p[0] - e.v[0] * 1.6, e.p[1] - e.v[1] * 1.6], e.r * (0.5 + 0.5 * q), e.r * 4.5, *c, (q * 1.6).min(1.0)) } }
        // 6. le bas du cadre passe devant, avec le pseudo gravé dessus
        if let Some(t) = &self.tour { for y in 0..t.h { if let Some((a, b, s)) = coupe(t.ou, t.l, y, l, h) { for (d, s) in d[a..a + b].iter_mut().zip(&t.devant[y * t.l + s..][..b]) { if *s != 0 { par_dessus(d, *s) } } } } }
        if let (Some((w, hh, t)), Some((c, _, _))) = (&self.nom, self.plaque) { for y in 0..*hh { if let Some((a, b, s)) = coupe([c[0] - *w as i32 / 2, c[1] - *hh as i32 / 2], *w, y, l, h) { for (d, s) in d[a..a + b].iter_mut().zip(&t[y * w + s..][..b]) { if *s != 0 { par_dessus(d, *s) } } } } }
        if let Some((s, v, _)) = &self.vol { for o in v.iter().filter(|o| o.devant) { s[o.q].pose(d, l, h, (o.tour as i32).rem_euclid(24) as usize, o.p[0], o.p[1], o.voit()) } }
        // 7. la couronne flotte au-dessus de la tête et la suit avec un peu de retard
        if let Some((s, p, v)) = &mut self.coiffe {
            let but = tete.map_or([self.pieds[0], self.haut - 0.04 * self.k], |(t, s)| [t[0] + s[0] + ou[0] as f32, t[1] + s[1] + ou[1] as f32]);
            if p[0].is_nan() { *p = but }
            for _ in 0..n { for i in 0..2 { v[i] = (v[i] + (but[i] - p[i]) * 0.22) * 0.6; p[i] += v[i] } }
            s.pose(d, l, h, (self.age * 0.3) as usize, p[0], (p[1] - s.h as f32 * 0.42 + (self.age * 0.07).sin() * self.k * 0.008).max(s.h as f32 / 2.0), 1.0);
        }
    }
    fn foudre(&mut self, px: &[u32], ou: [i32; 2], n: u32, cri: bool) {
        let Some((v, _, attente)) = &mut self.eclairs else { return };
        for e in v.iter_mut() { e.mort += n as f32 }
        v.retain(|e| e.mort < e.vie);
        *attente -= n as f32 * self.force;
        if self.force <= 0.02 || (*attente > 0.0 && !cri) { return }
        *attente = self.alea.e(2.0, 8.0);
        // un point au hasard sur le bord du perso
        let (lp, hp, a) = (self.lp, self.hp, &mut self.alea);
        let mut bord = || { for _ in 0..24 { let y = (a.n() * hp as f32) as usize % hp; let r = &px[y * lp..][..lp]; let g = a.n() < 0.5; if let Some(x) = if g { r.iter().position(|p| p >> 24 > 200) } else { r.iter().rposition(|p| p >> 24 > 200) } { return Some(([x as f32 + ou[0] as f32, y as f32 + ou[1] as f32], if g { -1.0f32 } else { 1.0 })) } } None };
        let Some((d, sens)) = bord() else { return };
        let loin = bord().filter(|f| (f.0[1] - d[1]).abs() < self.k * 0.45);
        let a = &mut self.alea;
        let f = loin.filter(|_| a.n() < 0.55).map_or_else(|| [d[0] + sens * a.e(0.06, 0.16) * self.k, d[1] + a.e(-0.28, 0.16) * self.k], |f| f.0);
        let brise = |a: &mut Alea, d: [f32; 2], f: [f32; 2], g: f32, bombe: f32| -> Vec<[f32; 2]> { let m = 9; (0..=m).map(|i| { let t = i as f32 / m as f32; let b = (t * std::f32::consts::PI).sin(); [d[0] + (f[0] - d[0]) * t + b * bombe + (a.n() - 0.5) * g * b.min(0.8), d[1] + (f[1] - d[1]) * t + (a.n() - 0.5) * g * b.min(0.8)] }).collect() };
        let pts = brise(a, d, f, self.k * 0.1, sens * self.k * 0.06);
        let (r, vie, derriere) = ((self.k * 0.0056).max(0.9) * self.force.max(0.85), a.e(4.0, 9.0), a.n() < 0.35);
        if a.n() < 0.6 { let c = pts[a.n().mul_add(5.0, 2.0) as usize]; let g = [c[0] + sens * a.e(0.03, 0.11) * self.k, c[1] + a.e(-0.1, 0.1) * self.k]; let p = brise(a, c, g, self.k * 0.05, 0.0); v.push(Eclair { pts: p, r: r * 0.6, mort: 0.0, vie: vie * 0.8, derriere }) }
        v.push(Eclair { pts, r, mort: 0.0, vie, derriere });
    }
    fn braises(&mut self, n: u32, cri: bool) {
        let Some((v, _)) = &mut self.etincelles else { return };
        let (k, a) = (self.k, &mut self.alea);
        for _ in 0..n {
            for e in v.iter_mut() { e.age += 1.0; e.p[0] += e.v[0]; e.p[1] += e.v[1]; e.v[0] = e.v[0] * 0.97 + (a.n() - 0.5) * k * 0.0028; e.v[1] = e.v[1] * 0.985 - k * 0.00035 }
            v.retain(|e| e.age < e.vie);
            let nb = self.force * 0.9 + if cri { 14.0 } else { 0.0 };
            for _ in 0..(nb + a.n()) as usize { if v.len() < 70 { v.push(Etincelle { p: [self.pieds[0] + (a.n() - 0.5) * k * 0.7, self.pieds[1] - a.n() * k * 0.45], v: [(a.n() - 0.5) * k * 0.01, -a.e(0.006, 0.02) * k * if cri { 1.7 } else { 1.0 }], r: a.e(0.005, 0.0105) * k, age: 0.0, vie: a.e(22.0, 52.0) }) } }
        }
    }
    fn envole(&mut self, n: u32, cri: bool, parle: bool) {
        let Some((s, v, genre)) = &mut self.vol else { return };
        let (k, a, genre, nq) = (self.k, &mut self.alea, *genre, s.len());
        let (cx, haut, bas) = (self.pieds[0], self.haut, self.pieds[1]);
        let large = if self.tour.is_some() { self.corps[0] as f32 * 0.5 } else { k * 0.5 };
        if genre == Vol::Tourne {
            // ils tournent autour de lui : devant, puis derrière
            if v.is_empty() { let m = 7; for i in 0..m { v.push(Objet { p: [0.0; 2], v: [0.0; 2], phase: i as f32 / m as f32, tour: a.n() * 24.0, q: (a.n() * nq as f32) as usize % nq, age: 0.0, vie: f32::MAX, devant: false }) } }
            let vite = 0.0042 * (1.0 + 1.3 * self.lueur + if self.crie { 1.5 } else { 0.0 });
            for o in v.iter_mut() {
                o.phase = (o.phase + vite * n as f32).fract(); o.tour += n as f32 * 0.45; o.age += n as f32;
                let t = o.phase * std::f32::consts::TAU;
                let r = large * 1.02;
                o.p = [cx + t.cos() * r, (haut * 0.45 + bas * 0.55) + t.sin() * k * 0.11 + (t * 2.0 + o.age * 0.03).sin() * k * 0.02];
                o.devant = t.sin() > 0.0;
            }
            return;
        }
        let n = if self.age < 1.5 { 90 } else { n };
        for _ in 0..n {
            let nb = if cri { 6.0 } else if genre == Vol::Tombe { 0.13 + 0.12 * parle as u32 as f32 } else { 0.05 + 0.16 * parle as u32 as f32 };
            for _ in 0..(nb + a.n()) as usize {
                if v.len() >= 26 { break }
                let devant = a.n() < 0.42;
                let x = cx + (a.n() - 0.5) * 2.0 * large * 1.05;
                let (p, vy) = if genre == Vol::Tombe { ([x, haut - 0.14 * k], a.e(0.0055, 0.011) * k) } else { ([x, bas - a.e(0.05, 0.6) * k], -a.e(0.005, 0.0105) * k * if cri { 1.6 } else { 1.0 }) };
                v.push(Objet { p, v: [(a.n() - 0.5) * 0.004 * k, vy], phase: a.n() * 6.3, tour: a.n() * 24.0, q: (a.n() * nq as f32) as usize % nq, age: 0.0, vie: if genre == Vol::Tombe { 1.18 * (bas - haut + 0.1 * k) / vy } else { a.e(60.0, 110.0) }, devant });
            }
            for o in v.iter_mut() { o.age += 1.0; o.tour += if genre == Vol::Tombe { 0.5 } else { 0.28 }; o.p[0] += o.v[0] + (o.age * 0.06 + o.phase).sin() * k * 0.0028; o.p[1] += o.v[1] }
            v.retain(|o| o.age < o.vie);
        }
    }
}
impl Objet { fn voit(&self) -> f32 { if self.vie == f32::MAX { 1.0 } else { (self.age / 8.0).min((self.vie - self.age) / 16.0).clamp(0.0, 1.0) } } }
impl Eclair { fn pose(&self, d: &mut [u32], l: usize, h: usize, c: [f32; 3], k: f32) { let q = 1.0 - (self.mort / self.vie).powi(2); for w in self.pts.windows(2) { trait_lumineux(d, l, h, w[0], w[1], self.r, self.r * 2.0 + k * 0.022, c, q) } } }
/// Ligne y d'une image posée en `ou` : (début dans la destination, longueur, début dans la source)
fn coupe(ou: [i32; 2], lp: usize, y: usize, l: usize, h: usize) -> Option<(usize, usize, usize)> {
    let v = ou[1] + y as i32;
    if v < 0 || v >= h as i32 { return None }
    let (a, b) = ((-ou[0]).clamp(0, lp as i32), (l as i32 - ou[0]).clamp(0, lp as i32));
    (a < b).then(|| (v as usize * l + (ou[0] + a) as usize, (b - a) as usize, a as usize))
}

/// Un perso au repos avec sa tenue, en PNG : pour la page des réglages.
pub fn apercu(c: &crate::perso::Cle, t: &Tenue, etat: Etat) -> Option<Vec<u8>> {
    let c = crate::perso::Cle { cadre: t.cadre().is_some(), skin: t.skin.clone(), ..c.clone() };
    let (px, g, tete) = match c.perso.strip_prefix("perso:") {
        Some(n) => { let j = crate::perso::charge_png(&crate::config::dossier().join("persos").join(n), &c).ok()?; let g = j.gabarit(c.hauteur); let [a, .., d, _] = j.vues; (if etat == Etat::Silence { a } else { d }, g, None) }
        None => { let (p, g, t) = crate::film::premiere(&c)?; (p, g, Some(t)) }
    };
    let (l, h, d) = match Habit::new(t, g, 7) { Some(mut a) => { let mut d = vec![0; a.l * a.h]; for _ in 0..if a.vit() { 45 } else { 9 } { a.compose(&px, 1, etat, 0.7, [0.0; 2], tete, &mut d) } (a.l, a.h, d) } None => (g.l, g.h, px) };
    png_de(l, h, &d)
}
pub fn png_de(l: usize, h: usize, d: &[u32]) -> Option<Vec<u8>> {
    let px: Vec<u8> = d.iter().flat_map(|p| { let a = (p >> 24).max(1); [16, 8, 0, 24].map(|b| if b == 24 { (p >> 24) as u8 } else { ((p >> b & 255) * 255 / a).min(255) as u8 }) }).collect();
    let mut o = vec![];
    let mut e = png::Encoder::new(&mut o, l as u32, h as u32);
    e.set_color(png::ColorType::Rgba); e.set_depth(png::BitDepth::Eight); e.set_compression(png::Compression::Fast);
    e.write_header().ok()?.write_image_data(&px).ok()?;
    Some(o)
}

#[cfg(test)]
mod essais {
    use super::*;
    use crate::perso::Cle;
    fn cle(p: &str, h: u32, cadrage: Cadrage) -> Cle { Cle { perso: p.into(), hauteur: h, cadrage, contour: false, cadre: false, skin: Default::default() } }
    /// Chaque cadre, effet, objet et coiffe se dessine, sans sortir de sa toile ni casser les couleurs.
    #[test]
    fn tout_s_habille() {
        let t = |c: &str, e: &str, o: &str, h: &str| Tenue { cadre: c.into(), effet: e.into(), objets: o.into(), coiffe: h.into(), ..Default::default() };
        let mut v: Vec<Tenue> = cadres().iter().map(|c| t(c.cle, "", "", "")).collect();
        v.extend(EFFETS.iter().map(|e| t("", e.0, "", ""))); v.extend(OBJETS.iter().map(|e| t("", "", e.0, ""))); v.extend(COIFFES.iter().map(|e| t("", "", "", e.0)));
        v.push(Tenue { fond: "aucun".into(), cadre_couleur: "#33ff88".into(), ..t("or", "flammes", "coeur", "couronne") });
        for t in v {
            let t = &t;
            let c = Cle { cadre: t.cadre().is_some(), ..cle("evan", 90, Cadrage::Entier) };
            let (px, g, tete) = crate::film::premiere(&c).unwrap();
            let mut h = Habit::new(t, g, 3).unwrap_or_else(|| panic!("{t:?}"));
            assert!(h.l >= g.corps[0] as usize && h.h >= g.corps[1] as usize && h.l < 400 && h.h < 400, "{} × {}", h.l, h.h);
            let mut d = vec![0; h.l * h.h];
            for i in 0..40 { h.compose(&px, 1, [Etat::Silence, Etat::Parle, Etat::Crie][i / 14], 0.6, [3.0, -40.0 + 2.0 * i as f32], Some(tete), &mut d) }
            assert!(d.iter().all(|p| { let a = p >> 24; (p >> 16 & 255) <= a + 1 && (p >> 8 & 255) <= a + 1 && (p & 255) <= a + 1 }), "{t:?}");
            assert!(d.iter().filter(|p| **p >> 24 > 200).count() > px.iter().filter(|p| **p >> 24 > 200).count() * 6 / 10, "{t:?}");
        }
        assert!(Habit::new(&Tenue::default(), crate::film::premiere(&cle("evan", 90, Cadrage::Entier)).unwrap().1, 1).is_none());
    }
    /// Pour voir : VUES=dossier QUOI=cadres|effets|objets|skins cargo test --release vues_habit -- --ignored --nocapture
    #[test]
    #[ignore]
    fn vues_habit() {
        let v = |n: &str, d: &str| std::env::var(n).unwrap_or(d.into());
        let o = std::path::PathBuf::from(v("VUES", "vues")); std::fs::create_dir_all(&o).unwrap();
        let persos = ["evan", "ink", "luna", "erzo"];
        let h: u32 = v("H", "280").parse().unwrap();
        let cad = match v("CADRAGE", "entier").as_str() { "buste" => Cadrage::Buste, "tete" => Cadrage::Tete, _ => Cadrage::Entier };
        let fait = |n: String, p: &str, t: Tenue, e: Etat| { let t0 = std::time::Instant::now(); std::fs::write(o.join(format!("{n}.png")), apercu(&cle(p, h, cad), &t, e).unwrap()).unwrap(); println!("{n} {:.0} ms", t0.elapsed().as_secs_f32() * 1000.0) };
        match v("QUOI", "cadres").as_str() {
            "cadres" => for (i, c) in cadres().iter().enumerate() { fait(format!("{}_{}", v("CADRAGE", "entier"), c.cle), persos[i % 4], Tenue { cadre: c.cle.into(), ..Default::default() }, Etat::Parle) },
            "effets" => for (i, (e, ..)) in EFFETS.iter().enumerate() { for (k, et) in [Etat::Silence, Etat::Parle, Etat::Crie].into_iter().enumerate() { fait(format!("{e}_{k}"), persos[i % 4], Tenue { effet: e.to_string(), ..Default::default() }, et) } },
            "objets" => { for (i, (e, _)) in OBJETS.iter().enumerate() { fait(format!("o_{e}"), persos[i % 4], Tenue { objets: e.to_string(), ..Default::default() }, Etat::Parle) } for p in persos { for c in COIFFES { fait(format!("c_{}_{p}", c.0), p, Tenue { coiffe: c.0.into(), ..Default::default() }, Etat::Parle) } } }
            _ => { for (i, m) in crate::skin::MATIERES.iter().enumerate() { fait(format!("m_{}", m.0), persos[i % 4], Tenue { skin: Skin { matiere: m.0.into(), ..Default::default() }, ..Default::default() }, Etat::Parle) }
                for p in persos { for (k, c) in ["#ff3b3b", "#ffd21f", "#22c55e", "#17181c", "#f4f4f8"].into_iter().enumerate() { let z = crate::skin::liste_zones(p); fait(format!("z_{p}_{k}"), p, Tenue { skin: Skin { matiere: String::new(), zones: [(z[k % z.len()].0.to_string(), c.to_string())].into() }, ..Default::default() }, Etat::Parle) } } }
        }
        // ce que ça coûte
        for t in [Tenue { cadre: "or".into(), ..Default::default() }, Tenue { effet: "flammes".into(), ..Default::default() }, Tenue { cadre: "lave".into(), effet: "flammes".into(), objets: "gemme".into(), coiffe: "couronne".into(), ..Default::default() }] {
            let (px, g, te) = crate::film::premiere(&Cle { cadre: t.cadre().is_some(), ..cle("evan", h, cad) }).unwrap();
            let mut a = Habit::new(&t, g, 1).unwrap(); let mut d = vec![0; a.l * a.h];
            let t0 = std::time::Instant::now();
            for i in 0..200 { a.compose(&px, 1, if i % 50 < 25 { Etat::Parle } else { Etat::Silence }, 0.5, [0.0; 2], Some(te), &mut d) }
            println!("{} × {} : {:.2} ms par image ({} {} {})", a.l, a.h, t0.elapsed().as_secs_f32() * 5.0, t.cadre, t.effet, t.objets);
        }
    }
}

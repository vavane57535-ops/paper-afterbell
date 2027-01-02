//! Les persos animés. Dans l'exe : de petites vidéos. À la première utilisation d'une taille, des fils de basse priorité préparent
//! chaque image à cette taille exacte et la rangent dans un cache sur le disque. Ensuite, montrer une image = lire quelques dizaines de Ko
//! déjà prêts et les recopier : presque rien pour le processeur, rien pour la carte graphique, et très peu de mémoire.

use crate::{perso::{Cadrage, Cle}, skin::Palette};
use marionnette::joue::{Image, Plan, Scene};
use openh264::{decoder::Decoder, formats::YUVSource, nal_units};
use parking_lot::Mutex;
use serde::Deserialize;
use std::{collections::{BTreeMap, VecDeque}, fs::File, io::{Read, Write}, path::{Path, PathBuf}, sync::{atomic::{AtomicUsize, Ordering::*}, Arc, OnceLock, Weak}};

#[derive(Deserialize)]
struct Fenetre { h: usize, b: [usize; 2], y: [usize; 2], ou: Vec<[usize; 4]> }
#[derive(Deserialize)]
struct Bobine { images: usize, boucle: bool, corps: [usize; 2], visage: Option<[usize; 2]>, fenetre: Option<Fenetre> }
#[derive(Deserialize)]
struct Fiche { cle: String, nom: String, couleur: String, l: usize, h: usize, corps: [i32; 4], tete: [i32; 4], buste: [i32; 4], ips: u32, gestes: Vec<String>, scenes: BTreeMap<String, Bobine>, passages: BTreeMap<String, BTreeMap<String, Vec<(u16, f32)>>> }

/// Un perso tel qu'il est rangé dans l'exe.
pub struct Paquet { f: Fiche, videos: &'static [u8], version: u32 }
impl Paquet {
    pub fn lit(o: &'static [u8]) -> Result<Self, String> {
        if o.len() < 16 || &o[..4] != b"GRV4" { return Err("paquet illisible".into()) }
        let n = |i: usize| u32::from_le_bytes(o[i..i + 4].try_into().unwrap());
        let (z, j) = (n(4) as usize, n(8) as usize);
        let mut t = Vec::with_capacity(j);
        flate2::read::ZlibDecoder::new(o.get(16..16 + z).ok_or("paquet coupé")?).read_to_end(&mut t).map_err(|e| e.to_string())?;
        Ok(Self { f: serde_json::from_slice(&t).map_err(|e| e.to_string())?, videos: &o[16 + z..], version: n(12) })
    }
    pub fn cle(&self) -> &str { &self.f.cle }
    pub fn nom(&self) -> &str { &self.f.nom }
    pub fn couleur(&self) -> &str { &self.f.couleur }
    pub fn plan(&self) -> Plan { Plan { ips: self.f.ips, scenes: self.f.scenes.iter().map(|(n, s)| (n.clone(), Scene { images: s.images, boucle: s.boucle })).collect(), gestes: self.f.gestes.clone(), passages: self.f.passages.clone() } }
    fn bout(&self, [a, n]: [usize; 2]) -> &'static [u8] { self.videos.get(a..a + n).unwrap_or(&[]) }
}

// ------------------------------------------------------------------------------------------------ mise à la taille
pub type Px = [f32; 4]; // B, V, R, transparence ; couleur déjà multipliée par la transparence

/// Filtre triangulaire : pour chaque point d'arrivée, (premier point source, poids)
pub fn poids(de: f32, n_src: usize, pas: f32, n: usize) -> Vec<(usize, Vec<f32>)> {
    let s = pas.max(1.0);
    (0..n).map(|i| {
        let c = de + (i as f32 + 0.5) * pas - 0.5;
        let (a, b) = (((c - s).ceil().max(0.0)) as usize, ((c + s).floor().min(n_src as f32 - 1.0)).max(0.0) as usize);
        let mut w: Vec<f32> = (a..=b.max(a)).map(|k| (1.0 - (k as f32 - c).abs() / s).max(0.0)).collect();
        let t: f32 = w.iter().sum();
        if t > 1e-6 { w.iter_mut().for_each(|v| *v /= t) } else { w.fill(0.0) }
        (a.min(n_src - 1), w)
    }).collect()
}

/// Où tombe le perso dans sa fenêtre, pour une taille donnée.
struct Mise { l: usize, h: usize, marge: usize, tl: usize, th: usize, wx: Vec<(usize, Vec<f32>)>, wy: Vec<(usize, Vec<f32>)>, fondu: [Vec<f32>; 2], trait_: f32, disque: Vec<(isize, isize, f32)>, ech: f32, ox: f32, oy: f32 }
impl Mise {
    fn new(f: &Fiche, c: &Cle) -> Self {
        let plein = c.cadrage == Cadrage::Entier;
        let mut r = match c.cadrage { Cadrage::Entier => [0, 0, f.l as i32, f.h as i32], Cadrage::Buste => f.buste, Cadrage::Tete => f.tete }.map(|v| v as f32);
        let ech = if plein { c.hauteur as f32 / (f.corps[3] - f.corps[1]) as f32 } else { c.hauteur as f32 * 0.72 / (r[3] - r[1]) };
        // dans un cadre : tout ce qui est au-dessus de la coupe, sur toute la largeur
        if c.cadre { r = [0.0, 0.0, f.l as f32, r[3]] }
        let plein = plein || c.cadre;
        let (l, h) = (((r[2] - r[0]) * ech).round().max(8.0) as usize, ((r[3] - r[1]) * ech).round().max(8.0) as usize);
        let trait_ = if c.contour { (c.hauteur as f32 * 0.012).clamp(2.0, 7.0) } else { 0.0 };
        let marge = if c.contour { trait_.ceil() as usize + 1 } else { 0 };
        let (mut disque, n) = (vec![], trait_.ceil() as isize);
        for y in -n..=n { for x in -n..=n { let f = (trait_ + 0.5 - ((x * x + y * y) as f32).sqrt()).min(1.0); if f > 0.0 { disque.push((x, y, f)) } } }
        // bord coupé (buste, tête) : il s'efface en douceur
        let doux = |x: f32| { let x = x.clamp(0.0, 1.0); x * x * (3.0 - 2.0 * x) };
        let (b, lf, hf) = (0.08 * h as f32, l as f32, h as f32);
        let fx = (0..l).map(|x| { let x = x as f32 + 0.5; let g = if plein || r[0] <= 0.0 { 1.0 } else { x / b }; let d = if plein || r[2] >= f.l as f32 { 1.0 } else { (lf - x) / b }; doux(g.min(d)) }).collect();
        let fy = (0..h).map(|y| if plein { 1.0 } else { doux((hf - y as f32 - 0.5) / (1.4 * b)) }).collect();
        Self { l, h, marge, tl: l + 2 * marge, th: h + 2 * marge, wx: poids(r[0], f.l, (r[2] - r[0]) / l as f32, l), wy: poids(r[1], f.h, (r[3] - r[1]) / h as f32, h), fondu: [fx, fy], trait_, disque, ech, ox: r[0], oy: r[1] }
    }
    /// Points d'arrivée touchés par la zone source [x0, x1[ × [y0, y1[
    fn zone(&self, z: [usize; 4]) -> [usize; 4] {
        let c = |w: &[(usize, Vec<f32>)], a: usize, b: usize| (w.iter().position(|q| q.0 + q.1.len() > a).unwrap_or(w.len()), w.iter().rposition(|q| q.0 < b).map_or(0, |i| i + 1));
        let ((x0, x1), (y0, y1)) = (c(&self.wx, z[0], z[2]), c(&self.wy, z[1], z[3]));
        [x0, y0, x1.max(x0), y1.max(y0)]
    }
    /// Calcule la zone d'arrivée `z` dans `d` (image tl × th).
    fn reduit(&self, s: &[Px], ls: usize, d: &mut [Px], z: [usize; 4], lignes: &mut Vec<Px>) {
        let [x0, y0, x1, y1] = z;
        if x0 >= x1 || y0 >= y1 { return }
        let lz = x1 - x0;
        let (sy0, sy1) = (self.wy[y0].0, self.wy[y0..y1].iter().map(|w| w.0 + w.1.len()).max().unwrap());
        lignes.clear();
        for y in sy0..sy1 {
            let src = &s[y * ls..(y + 1) * ls];
            lignes.extend(self.wx[x0..x1].iter().map(|(a, w)| { let mut o = [0f32; 4]; for (c, p) in src[*a..].iter().zip(w) { for k in 0..4 { o[k] += c[k] * p } } o }));
        }
        for y in y0..y1 {
            let o = &mut d[(y + self.marge) * self.tl + self.marge + x0..][..lz];
            o.fill([0.0; 4]);
            let (a, w) = &self.wy[y];
            for (j, p) in w.iter().enumerate() { for (o, s) in o.iter_mut().zip(&lignes[(a + j - sy0) * lz..][..lz]) { for k in 0..4 { o[k] += s[k] * p } } }
        }
    }
    /// Point final : le bord coupé s'efface après le contour, pour que le blanc n'y bave pas.
    fn range(&self, n: &[Px], x: usize, y: usize) -> u32 {
        let f = self.fondu[0][x.saturating_sub(self.marge).min(self.l - 1)] * self.fondu[1][y.saturating_sub(self.marge).min(self.h - 1)];
        range(&n[y * self.tl + x].map(|c| c * f))
    }
    /// Contour blanc façon autocollant, autour de ce qui est plein (pas autour des lueurs).
    /// Seuls les points du bord posent leur disque : l'intérieur et le vide ne coûtent rien.
    fn contour(&self, s: &[Px], d: &mut [Px], z: [usize; 4], bord: &mut Vec<f32>) {
        let (n, tl, th) = (self.trait_.ceil() as usize, self.tl, self.th);
        bord.clear();
        bord.resize(tl * th, 0.0);
        let plein = |i: usize| (s[i][3] - 190.0) * 3.93;
        for y in z[1].saturating_sub(n)..(z[3] + n).min(th) { for x in z[0].saturating_sub(n)..(z[2] + n).min(tl) {
            let i = y * tl + x;
            let v = plein(i).min(255.0);
            if v <= 0.0 || (x > 0 && y > 0 && x + 1 < tl && y + 1 < th && v >= 254.0 && [i - 1, i + 1, i - tl, i + tl].iter().all(|&j| plein(j) >= 254.0)) { continue }
            for &(a, b, f) in &self.disque { let (u, w) = (x as isize + a, y as isize + b); if u >= 0 && w >= 0 && u < tl as isize && w < th as isize { let o = &mut bord[w as usize * tl + u as usize]; *o = o.max(v * f) } }
        } }
        for y in z[1]..z[3] { for x in z[0]..z[2] { let o = y * tl + x; let m = (bord[o] - s[o][3]).max(0.0); d[o] = s[o].map(|c| c + m) } }
    }
}
/// Trop peu différent pour se voir (grain de la compression) : on garde le corps, pour que bouche et paupières ne se marchent pas dessus.
fn proche(a: u32, b: u32) -> bool { (0..4).all(|k| ((a >> (8 * k) & 255) as i32 - (b >> (8 * k) & 255) as i32).abs() <= 9) }
pub fn range(c: &Px) -> u32 { let a = (c[3] + 0.5) as u32; if a < 3 { return 0 } let v = |x: f32| ((x + 0.5).max(0.0) as u32).min(a); a << 24 | v(c[2]) << 16 | v(c[1]) << 8 | v(c[0]) }

// ------------------------------------------------------------------------------------------------ vidéo -> images prêtes
struct Lecteur { d: Decoder, nal: std::vec::IntoIter<&'static [u8]>, file: VecDeque<Plans>, fini: bool }
struct Plans { y: Vec<u8>, u: Vec<u8>, v: Vec<u8>, sy: usize, sc: usize }
impl Lecteur {
    fn new(o: &'static [u8]) -> Result<Self, String> { Ok(Self { d: Decoder::new().map_err(|e| e.to_string())?, nal: nal_units(o).collect::<Vec<_>>().into_iter(), file: VecDeque::new(), fini: false }) }
    fn suivante(&mut self) -> Result<Plans, String> {
        fn garde(y: &openh264::decoder::DecodedYUV) -> Plans { let s = y.strides(); Plans { y: y.y().to_vec(), u: y.u().to_vec(), v: y.v().to_vec(), sy: s.0, sc: s.1 } }
        loop {
            if let Some(p) = self.file.pop_front() { return Ok(p) }
            match self.nal.next() {
                Some(n) => if let Some(y) = self.d.decode(n).map_err(|e| e.to_string())? { self.file.push_back(garde(&y)) },
                None if !self.fini => { self.fini = true; for y in self.d.flush_remaining().map_err(|e| e.to_string())? { self.file.push_back(garde(&y)) } }
                None => return Err("vidéo trop courte".into()),
            }
        }
    }
}
impl Plans {
    fn lum(&self, x: usize, y: usize) -> f32 { ((self.y[y * self.sy + x] as f32 - 16.0) * 1.164_383_6).clamp(0.0, 255.0) }
    /// Couleur en (x, y), transparence `a` lue ailleurs dans la même image
    fn couleur(&self, x: usize, y: usize, a: f32) -> Px {
        let a = if a < 3.0 { return [0.0; 4] } else if a > 251.0 { 255.0 } else { a };
        let (c, k) = ((self.y[y * self.sy + x] as f32 - 16.0) * 1.164_383_6, y / 2 * self.sc + x / 2);
        let (u, v) = (self.u[k] as f32 - 128.0, self.v[k] as f32 - 128.0);
        let m = |x: f32| x.clamp(0.0, 255.0) * a / 255.0;
        [m(c + 2.112_402 * u), m(c - 0.213_249 * u - 0.532_909 * v), m(c + 1.792_741 * v), a]
    }
}

/// Toutes les images d'un mouvement, prêtes et compressées, telles qu'écrites sur le disque.
/// Par image : 7 morceaux (corps, 4 bouches, 2 paupières) = où ils sont dans le fichier + leur rectangle.
const MAGIE: u32 = 0x4752_5632;
const BOUCHES: usize = 4;
const MORCEAUX: usize = 3 + BOUCHES;
const ENTREE: usize = 16;
/// point d'un morceau de visage qui ne change pas (transparence nulle avec du bleu : n'existe pas dans une vraie image)
const PAREIL: u32 = 1;

/// Forme de l'œil dans l'image `i` (là où la paupière fermée change quelque chose, moins un petit bord), mise à la taille : 0..1 par point d'arrivée.
/// `k` : 0 ouvert, 1 à moitié fermé (on retire ce que la paupière couvre), 2 fermé (plus d'œil).
fn oeil(v: &Plans, f: &Fenetre, i: usize, m: &Mise, [l, h]: [usize; 2], k: usize) -> Vec<f32> {
    let mut o = vec![0f32; m.tl * m.th];
    if k == 2 || f.y[0] == 0 { return o }
    let ([w, hh], [_, _, fx, fy]) = (f.y, f.ou[i]);
    let lit = |n: usize, x: usize, y: usize| (v.lum(BOUCHES * f.b[0] + n * w + x, 2 * f.h + y) / 255.0).clamp(0.0, 1.0);
    const R: usize = 3;
    let mut s = vec![[0f32; 4]; l * h];
    for y in 0..hh { for x in 0..w {
        if lit(1, x, y) < 0.5 { continue }
        // rogné de quelques points : le bord du masque déborde sur la fourrure
        let plein = x >= R && y >= R && x + R < w && y + R < hh && [(0, R), (2 * R, R), (R, 0), (R, 2 * R), (R / 2, R / 2), (R * 3 / 2, R / 2), (R / 2, R * 3 / 2), (R * 3 / 2, R * 3 / 2)].iter().all(|(a, b)| lit(1, x + a - R, y + b - R) > 0.5);
        if plein && fy + y < h && fx + x < l { s[(fy + y) * l + fx + x] = [1.0 - if k == 1 { lit(0, x, y) } else { 0.0 }; 4] }
    } }
    let mut d = vec![[0f32; 4]; m.tl * m.th];
    m.reduit(&s, l, &mut d, m.zone([fx, fy, (fx + w).min(l), (fy + hh).min(h)]), &mut vec![]);
    for (o, d) in o.iter_mut().zip(&d) { *o = d[0] }
    o
}

fn fabrique(p: &Paquet, nom: &str, m: &Mise, couleurs: Option<&Palette>, arret: &dyn Fn() -> bool) -> Result<Option<Vec<u8>>, String> {
    let (s, l, h) = (&p.f.scenes[nom], p.f.l, p.f.h);
    let mut corps = Lecteur::new(p.bout(s.corps))?;
    let mut visage = s.visage.map(|v| Lecteur::new(p.bout(v))).transpose()?;
    let mut tete = vec![0u8; 8 + s.images * MORCEAUX * ENTREE];
    tete[..4].copy_from_slice(&MAGIE.to_le_bytes());
    tete[4..8].copy_from_slice(&(s.images as u32).to_le_bytes());
    let mut o = tete;
    let (mut src, mut brut, mut net, mut lignes) = (vec![[0f32; 4]; l * h], vec![[0f32; 4]; m.tl * m.th], vec![[0f32; 4]; m.tl * m.th], vec![]);
    let (mut base, mut mor, mut bord) = (vec![0u32; m.tl * m.th], vec![], vec![]);
    let pose = |o: &mut Vec<u8>, i: usize, k: usize, [x0, y0, x1, y1]: [usize; 4], px: &[u32]| {
        if x0 >= x1 || y0 >= y1 { return }
        let z = lz4_flex::block::compress(unsafe { std::slice::from_raw_parts(px.as_ptr() as *const u8, px.len() * 4) });
        let e = 8 + (i * MORCEAUX + k) * ENTREE;
        let (a, n) = (o.len() as u32, z.len() as u32);
        o[e..e + 4].copy_from_slice(&a.to_le_bytes());
        o[e + 4..e + 8].copy_from_slice(&n.to_le_bytes());
        for (j, v) in [x0, y0, x1 - x0, y1 - y0].into_iter().enumerate() { o[e + 8 + 2 * j..e + 10 + 2 * j].copy_from_slice(&(v as u16).to_le_bytes()) }
        o.extend_from_slice(&z);
    };
    for i in 0..s.images {
        if arret() { return Ok(None) }
        let c = corps.suivante()?;
        for y in 0..h { for x in 0..l { src[y * l + x] = c.couleur(x, y, c.lum(x, y + h)) } }
        m.reduit(&src, l, &mut brut, [0, 0, m.l, m.h], &mut lignes);
        let vis = match (&mut visage, &s.fenetre) { (Some(v), Some(f)) => Some((v.suivante()?, f)), _ => None };
        let yeux = match (&vis, couleurs) { (Some((v, f)), Some(_)) => Some([0, 1, 2].map(|k| oeil(v, f, i, m, [l, h], k))), _ => None };
        let teint = |brut: &mut [Px], z: [usize; 4], k: usize| if let Some(c) = couleurs { for y in z[1]..z[3] { let a = (y + m.marge) * m.tl + m.marge; for x in a + z[0]..a + z[2] { c.teint(&mut brut[x], yeux.as_ref().map_or(0.0, |o| o[k][x])) } } };
        teint(&mut brut, [0, 0, m.l, m.h], 0);
        if m.marge > 0 { m.contour(&brut, &mut net, [0, 0, m.tl, m.th], &mut bord) } else { net.copy_from_slice(&brut) }
        let (mut x0, mut y0, mut x1, mut y1) = (m.tl, m.th, 0, 0);
        for y in 0..m.th { for x in 0..m.tl { let q = m.range(&net, x, y); base[y * m.tl + x] = q; if q != 0 { (x0, x1, y0, y1) = (x0.min(x), x1.max(x + 1), y0.min(y), y1.max(y + 1)) } } }
        mor.clear();
        for y in y0..y1 { mor.extend_from_slice(&base[y * m.tl + x0..y * m.tl + x1]) }
        pose(&mut o, i, 0, [x0, y0, x1, y1], &mor);
        let Some((v, f)) = &vis else { continue };
        for k in 0..BOUCHES + 2 {
            let bouche = k < BOUCHES;
            let ([w, hh], [fx, fy]) = if bouche { (f.b, [f.ou[i][0], f.ou[i][1]]) } else { (f.y, [f.ou[i][2], f.ou[i][3]]) };
            let gx = if bouche { k * f.b[0] } else { BOUCHES * f.b[0] + (k - BOUCHES) * f.y[0] };
            let avant: Vec<Px> = (0..hh).flat_map(|y| src[(fy + y) * l + fx..][..w].to_vec()).collect();
            let (mut a, mut b, mut c2, mut d2) = (w, hh, 0, 0);
            for y in 0..hh { for x in 0..w {
                let q = (v.lum(gx + x, 2 * f.h + y) / 255.0 * 1.25 - 0.12).clamp(0.0, 1.0);
                if q <= 0.0 { continue }
                let (n, d) = (v.couleur(gx + x, y, v.lum(gx + x, f.h + y)), &mut src[(fy + y) * l + fx + x]);
                for j in 0..4 { d[j] += (n[j] - d[j]) * q }
                (a, b, c2, d2) = (a.min(x), b.min(y), c2.max(x + 1), d2.max(y + 1));
            } }
            if c2 > a {
                let z = m.zone([fx + a, fy + b, fx + c2, fy + d2]);
                let garde: Vec<Px> = (z[1]..z[3]).flat_map(|y| brut[(y + m.marge) * m.tl + m.marge + z[0]..][..z[2] - z[0]].to_vec()).collect();
                m.reduit(&src, l, &mut brut, z, &mut lignes);
                teint(&mut brut, z, if bouche { 0 } else { k - BOUCHES + 1 });
                let g = m.marge;
                let r = [z[0], z[1], (z[2] + 2 * g).min(m.tl), (z[3] + 2 * g).min(m.th)];
                if g > 0 { m.contour(&brut, &mut net, r, &mut bord) } else { for y in r[1]..r[3] { let q = y * m.tl; net[q + r[0]..q + r[2]].copy_from_slice(&brut[q + r[0]..q + r[2]]) } }
                let (mut x0, mut y0, mut x1, mut y1) = (r[2], r[3], 0, 0);
                for y in r[1]..r[3] { for x in r[0]..r[2] { if !proche(m.range(&net, x, y), base[y * m.tl + x]) { (x0, x1, y0, y1) = (x0.min(x), x1.max(x + 1), y0.min(y), y1.max(y + 1)) } } }
                mor.clear();
                for y in y0..y1 { for x in x0..x1 { let (q, d) = (m.range(&net, x, y), base[y * m.tl + x]); mor.push(if proche(q, d) { PAREIL } else { q }) } }
                pose(&mut o, i, 1 + k, [x0, y0, x1, y1], &mor);
                for (j, y) in (z[1]..z[3]).enumerate() { let n = z[2] - z[0]; brut[(y + g) * m.tl + g + z[0]..][..n].copy_from_slice(&garde[j * n..(j + 1) * n]) }
            }
            for y in 0..hh { src[(fy + y) * l + fx..][..w].copy_from_slice(&avant[y * w..(y + 1) * w]) }
        }
    }
    Ok(Some(o))
}

/// Sa première image au repos, sans rien écrire sur le disque (pour la page des réglages).
pub fn premiere(c: &Cle) -> Option<(Vec<u32>, crate::habit::Gabarit, ([f32; 2], [f32; 2]))> {
    let p = crate::perso::paquet(&c.perso)?;
    let (f, m, l, h) = (Film::new(c.clone(), p, Path::new("")), Mise::new(&p.f, c), p.f.l, p.f.h);
    let s = p.f.scenes.get("repos")?;
    let v = Lecteur::new(p.bout(s.corps)).ok()?.suivante().ok()?;
    let src: Vec<Px> = (0..l * h).map(|i| v.couleur(i % l, i / l, v.lum(i % l, i / l + h))).collect();
    let mut brut = vec![[0f32; 4]; m.tl * m.th];
    m.reduit(&src, l, &mut brut, [0, 0, m.l, m.h], &mut vec![]);
    if let Some(q) = Palette::new(&c.perso, &c.skin) {
        let o = match (s.visage, &s.fenetre) { (Some(v), Some(f)) => Some(oeil(&Lecteur::new(p.bout(v)).ok()?.suivante().ok()?, f, 0, &m, [l, h], 0)), _ => None };
        for (i, p) in brut.iter_mut().enumerate() { q.teint(p, o.as_ref().map_or(0.0, |o| o[i])) }
    }
    if m.marge > 0 { let b = brut.clone(); m.contour(&b, &mut brut, [0, 0, m.tl, m.th], &mut vec![]) }
    let px = (0..m.tl * m.th).map(|i| m.range(&brut, i % m.tl, i / m.tl)).collect();
    Some((px, f.gabarit(), f.tete(&Image { scene: f.noms.iter().position(|n| n == "repos")? as u8, i: 0, yeux: 0, bouche: 0, avant: None }, false).unwrap_or_default()))
}

// ------------------------------------------------------------------------------------------------ cache et lecture
struct Bande { f: File, tete: Vec<u8> }
impl Bande {
    fn ouvre(p: &Path, images: usize) -> Option<Self> {
        let mut f = File::open(p).ok()?;
        let mut tete = vec![0; 8 + images * MORCEAUX * ENTREE];
        f.read_exact(&mut tete).ok()?;
        let n = |i: usize| u32::from_le_bytes(tete[i..i + 4].try_into().unwrap());
        (n(0) == MAGIE && n(4) as usize == images).then_some(())?;
        // le dernier morceau doit tenir dans le fichier (arrêt brutal, disque plein…)
        let fin = (0..images * MORCEAUX).map(|k| n(8 + k * ENTREE) as u64 + n(12 + k * ENTREE) as u64).max()?;
        (f.metadata().ok()?.len() >= fin).then_some(Self { f, tete })
    }
    fn lis(&self, a: u64, o: &mut [u8]) -> std::io::Result<()> {
        #[cfg(windows)] { use std::os::windows::fs::FileExt; let mut k = 0; while k < o.len() { let n = self.f.seek_read(&mut o[k..], a + k as u64)?; if n == 0 { return Err(std::io::ErrorKind::UnexpectedEof.into()) } k += n } Ok(()) }
        #[cfg(unix)] { use std::os::unix::fs::FileExt; self.f.read_exact_at(o, a) }
    }
    /// Lit un morceau : rectangle, et ses points dans `t.px`.
    fn morceau(&self, i: usize, k: usize, t: &mut Tampon) -> Option<[usize; 4]> {
        let e = &self.tete[8 + (i * MORCEAUX + k) * ENTREE..][..ENTREE];
        let (a, n) = (u32::from_le_bytes(e[..4].try_into().unwrap()), u32::from_le_bytes(e[4..8].try_into().unwrap()) as usize);
        if n == 0 { return None }
        let r: [usize; 4] = std::array::from_fn(|j| u16::from_le_bytes(e[8 + 2 * j..10 + 2 * j].try_into().unwrap()) as usize);
        t.z.resize(n, 0);
        self.lis(a as u64, &mut t.z).ok()?;
        t.px.resize(r[2] * r[3], 0);
        let o = unsafe { std::slice::from_raw_parts_mut(t.px.as_mut_ptr() as *mut u8, t.px.len() * 4) };
        (lz4_flex::block::decompress_into(&t.z, o).ok()? == o.len()).then_some(r)
    }
}
#[derive(Default)]
pub struct Tampon { z: Vec<u8>, px: Vec<u32>, autre: Vec<u32> }

/// Un perso à une taille donnée.
pub struct Film {
    pub cle: Cle, pub l: usize, pub h: usize,
    /// milieu des pieds dans l'image, et taille du corps
    pub ancre: [i32; 2], pub corps: [i32; 2],
    /// coin et échelle de l'image d'origine
    place: [f32; 4],
    paquet: &'static Paquet, noms: Vec<String>, bandes: Vec<OnceLock<Bande>>, faites: AtomicUsize, dossier: PathBuf,
}
impl Film {
    pub fn new(cle: Cle, paquet: &'static Paquet, cache: &Path) -> Self {
        let m = Mise::new(&paquet.f, &cle);
        let c = paquet.f.corps.map(|v| v as f32);
        let g = m.marge as f32;
        let ax = ((c[0] + c[2]) / 2.0 - m.ox) * m.ech + g;
        let bas = if cle.cadrage == Cadrage::Entier { (c[3] - m.oy) * m.ech + g } else { m.th as f32 };
        let corps = match cle.cadrage { Cadrage::Entier => [((c[2] - c[0]) * m.ech) as i32, bas as i32], q if cle.cadre => { let b = if q == Cadrage::Buste { paquet.f.buste } else { paquet.f.tete }; [((b[2] - b[0]) as f32 * m.ech) as i32, ((b[3] - b[1]) as f32 * m.ech) as i32] } _ => [m.l as i32, bas as i32] };
        let dossier = cache.join(format!("{}-{}-{}{}{}-{:08x}{}", cle.perso, cle.hauteur, ["entier", "buste", "tete"][cle.cadrage as usize], if cle.cadre { "-k" } else { "" }, if cle.contour { "-c" } else { "" }, paquet.version, cle.skin.signe()));
        let noms: Vec<String> = paquet.f.scenes.keys().cloned().collect();
        Self { l: m.tl, h: m.th, ancre: [ax.round() as i32, bas.round() as i32], corps, place: [m.ox, m.oy, m.ech, g], bandes: noms.iter().map(|_| OnceLock::new()).collect(), noms, paquet, cle, faites: 0.into(), dossier }
    }
    pub fn plan(&self) -> Plan { self.paquet.plan() }
    pub fn gabarit(&self) -> crate::habit::Gabarit { crate::habit::Gabarit { l: self.l, h: self.h, ancre: self.ancre, corps: self.corps, hauteur: self.cle.hauteur } }
    /// Le point entre ses yeux dans cette image, et ce qu'il faut ajouter pour arriver au sommet de sa tête.
    pub fn tete(&self, im: &Image, miroir: bool) -> Option<([f32; 2], [f32; 2])> {
        let f = &self.paquet.f;
        let yeux = |n: &str, i: usize| f.scenes.get(n)?.fenetre.as_ref().and_then(|w| w.ou.get(i).map(|o| [o[2] as f32 + w.y[0] as f32 / 2.0, o[3] as f32 + w.y[1] as f32 / 2.0]));
        let ([ox, oy, e, g], c, r) = (self.place, yeux(self.noms.get(im.scene as usize)?, im.i as usize)?, yeux("repos", 0)?);
        let s = [((f.tete[0] + f.tete[2]) as f32 / 2.0 - r[0]) * 0.35 * e, (f.corps[1] as f32 - r[1]) * e];
        let p = [(c[0] - ox) * e + g, (c[1] - oy) * e + g];
        Some(if miroir { ([self.l as f32 - p[0], p[1]], [-s[0], s[1]]) } else { (p, s) })
    }
    /// Assez pour l'afficher au repos / tout est là
    pub fn visible(&self) -> bool { self.noms.iter().position(|n| n == "repos").is_some_and(|i| self.bandes[i].get().is_some()) }
    pub fn complet(&self) -> bool { self.faites.load(Acquire) == self.noms.len() }
    fn ouvre(&self, i: usize) -> bool {
        let Some(b) = Bande::ouvre(&self.dossier.join(format!("{}.bin", self.noms[i])), self.paquet.f.scenes[&self.noms[i]].images) else { return false };
        if self.bandes[i].set(b).is_ok() { self.faites.fetch_add(1, Release); }
        true
    }
    pub fn prepare(&self, i: usize, arret: &dyn Fn() -> bool) -> Result<bool, String> {
        if self.bandes[i].get().is_some() || self.ouvre(i) { return Ok(true) }
        let Some(o) = fabrique(self.paquet, &self.noms[i], &Mise::new(&self.paquet.f, &self.cle), Palette::new(&self.cle.perso, &self.cle.skin).as_ref(), arret)? else { return Ok(false) };
        let f = self.dossier.join(format!("{}.bin", self.noms[i]));
        let t = f.with_extension(format!("{}.tmp", std::process::id()));
        let ecrit = || -> std::io::Result<()> { std::fs::create_dir_all(&self.dossier)?; let mut g = File::create(&t)?; g.write_all(&o)?; drop(g); std::fs::rename(&t, &f) };
        ecrit().map_err(|e| { let _ = std::fs::remove_file(&t); format!("cache impossible à écrire : {e}") })?;
        if self.ouvre(i) { Ok(true) } else { Err("cache illisible".into()) }
    }
    /// Dessine une image dans `d` (l × h). Rend faux si elle n'est pas prête.
    pub fn compose(&self, im: &Image, miroir: bool, d: &mut [u32], t: &mut Tampon) -> bool {
        if !self.une(im.scene, im.i, im.yeux, im.bouche, d, t) { return false }
        // passage d'un mouvement à l'autre : fondu de trois images
        if let Some((s, i, k)) = im.avant {
            let mut a = std::mem::take(&mut t.autre);
            a.resize(self.l * self.h, 0);
            if self.une(s, i, im.yeux, im.bouche, &mut a, t) {
                let k = k as u32 * 64;
                for (d, a) in d.iter_mut().zip(&a) { if *d != *a { let m = |x: u32, y: u32| ((x & 0xFF00FF) * (256 - k) + (y & 0xFF00FF) * k) >> 8 & 0xFF00FF; *d = m(*d, *a) | m(*d >> 8, *a >> 8) << 8 } }
            }
            t.autre = a;
        }
        if miroir { for l in d.chunks_exact_mut(self.l) { l.reverse() } }
        true
    }
    fn une(&self, s: u8, i: u16, yeux: u8, bouche: u8, d: &mut [u32], t: &mut Tampon) -> bool {
        let Some(b) = self.bandes.get(s as usize).and_then(|b| b.get()) else { return false };
        let i = (i as usize).min(self.paquet.f.scenes[&self.noms[s as usize]].images - 1);
        let Some([x, y, w, h]) = b.morceau(i, 0, t) else { return false };
        if x + w > self.l || y + h > self.h { return false }
        d.fill(0);
        for j in 0..h { d[(y + j) * self.l + x..][..w].copy_from_slice(&t.px[j * w..(j + 1) * w]) }
        for k in [(bouche > 0).then_some(bouche as usize), (yeux > 0).then_some(BOUCHES + yeux as usize)].into_iter().flatten() {
            let Some([x, y, w, h]) = b.morceau(i, k, t) else { continue };
            if x + w > self.l || y + h > self.h { continue }
            for j in 0..h { for (d, s) in d[(y + j) * self.l + x..][..w].iter_mut().zip(&t.px[j * w..(j + 1) * w]) { if *s != PAREIL { *d = *s } } }
        }
        true
    }
}

/// Prépare les films en arrière-plan, et se souvient de ceux qui servent.
pub struct Atelier { cache: PathBuf, films: Mutex<Vec<Weak<Film>>>, file: Mutex<VecDeque<(Weak<Film>, usize)>>, fils: AtomicUsize, averti: Box<dyn Fn(Option<String>) + Send + Sync>, debut_fil: fn() }
impl Atelier {
    pub fn new(cache: PathBuf, debut_fil: fn(), averti: impl Fn(Option<String>) + Send + Sync + 'static) -> Arc<Self> { Arc::new(Self { cache, films: Default::default(), file: Default::default(), fils: 0.into(), averti: Box::new(averti), debut_fil }) }
    pub fn film(self: &Arc<Self>, cle: &Cle) -> Option<Arc<Film>> {
        let mut v = self.films.lock();
        v.retain(|f| f.strong_count() > 0);
        if let Some(f) = v.iter().filter_map(|f| f.upgrade()).find(|f| f.cle == *cle) { return Some(f) }
        let f = Arc::new(Film::new(cle.clone(), crate::perso::paquet(&cle.perso)?, &self.cache));
        v.push(Arc::downgrade(&f));
        drop(v);
        let mut reste: Vec<usize> = (0..f.noms.len()).filter(|&i| !f.ouvre(i)).collect();
        if reste.is_empty() { let _ = File::create(f.dossier.join("vu")); return Some(f) }
        reste.sort_by_key(|&i| f.noms[i] != "repos");
        let mut file = self.file.lock();
        // le repos d'abord : le perso apparaît tout de suite, ses gestes arrivent après
        let presse = f.noms[reste[0]] == "repos";
        for (n, i) in reste.into_iter().enumerate() { if n == 0 && presse { file.push_front((Arc::downgrade(&f), i)) } else { file.push_back((Arc::downgrade(&f), i)) } }
        drop(file);
        let max = std::thread::available_parallelism().map_or(1, |n| (n.get() / 2).clamp(1, 4)) + presse as usize;
        while self.fils.load(Relaxed) < max {
            self.fils.fetch_add(1, Relaxed);
            let a = self.clone();
            if std::thread::Builder::new().name("images".into()).spawn(move || a.travaille()).is_err() { self.fils.fetch_sub(1, Relaxed); break }
        }
        Some(f)
    }
    /// Place prise sur le disque (octets)
    pub fn place(cache: &Path) -> u64 { std::fs::read_dir(cache).into_iter().flatten().flatten().flat_map(|d| std::fs::read_dir(d.path()).into_iter().flatten().flatten()).filter_map(|f| f.metadata().ok()).map(|m| m.len()).sum() }
    fn travaille(self: Arc<Self>) {
        (self.debut_fil)();
        loop {
            let Some((w, i)) = self.file.lock().pop_front() else { break };
            let Some(f) = w.upgrade() else { continue };
            // plus personne n'en veut (on a encore changé de taille) : on laisse tomber
            let arret = || Arc::strong_count(&f) < 2;
            match f.prepare(i, &arret) {
                Ok(true) => if f.complet() { let _ = File::create(f.dossier.join("vu")); self.menage(); (self.averti)(None) } else if f.noms[i] == "repos" { (self.averti)(None) },
                Ok(false) => {}
                Err(e) => (self.averti)(Some(format!("{} : {e}", f.cle.perso))),
            }
        }
        self.fils.fetch_sub(1, Relaxed);
        // une demande arrivée juste pendant qu'on s'arrêtait
        if !self.file.lock().is_empty() && self.fils.fetch_add(1, Relaxed) == 0 { self.travaille() }
    }
    /// Garde les tailles en service et les deux dernières autres.
    fn menage(&self) {
        let garde: Vec<PathBuf> = self.films.lock().iter().filter_map(|f| f.upgrade()).map(|f| f.dossier.clone()).collect();
        let mut v: Vec<_> = std::fs::read_dir(&self.cache).into_iter().flatten().flatten().map(|e| e.path()).filter(|p| p.is_dir() && !garde.contains(p)).map(|p| (std::fs::metadata(p.join("vu")).and_then(|m| m.modified()).unwrap_or(std::time::UNIX_EPOCH), p)).collect();
        v.sort();
        for (_, p) in v.iter().rev().skip(2) { let _ = std::fs::remove_dir_all(p); }
    }
}

/// Recopie dans `vers` ce qui a changé dans `neuf` et rend le rectangle touché [x0, y0, x1, y1] (rien si tout est pareil).
#[cfg_attr(not(windows), allow(dead_code))]
pub fn change(neuf: &[u32], vers: &mut [u32], l: usize) -> Option<[usize; 4]> {
    let mut r: Option<[usize; 4]> = None;
    for (y, (n, v)) in neuf.chunks_exact(l).zip(vers.chunks_exact_mut(l)).enumerate() {
        if n == v { continue }
        // on ne cherche les bords qu'en dehors de ce qu'on a déjà
        let (x0, x1) = r.map_or((l, 0), |r| (r[0], r[2]));
        let g = n[..x0].iter().zip(&v[..x0]).position(|(a, b)| a != b).unwrap_or(x0);
        let d = n[x1..].iter().zip(&v[x1..]).rposition(|(a, b)| a != b).map_or(x1, |i| x1 + i + 1);
        v[g..d].copy_from_slice(&n[g..d]);
        r = Some([g, r.map_or(y, |r| r[1]), d, y + 1]);
    }
    r
}

#[cfg(test)]
mod essais {
    use super::*;
    fn cle(perso: &str, hauteur: u32, cadrage: Cadrage, contour: bool) -> Cle { Cle { perso: perso.into(), hauteur, cadrage, contour, cadre: false, skin: Default::default() } }
    /// Chaque perso : le repos se prépare, se relit, et les bouches et paupières changent bien l'image sans toucher au reste.
    #[test]
    fn seul_ce_qui_bouge_part() {
        let l = 40; let mut vieux = vec![7u32; l * 30]; let mut neuf = vieux.clone();
        assert_eq!(change(&neuf, &mut vieux, l), None);
        for (x, y) in [(12, 5), (30, 9), (3, 20), (12, 21)] { neuf[y * l + x] = 1 }
        assert_eq!(change(&neuf, &mut vieux, l), Some([3, 5, 31, 22])); assert_eq!(neuf, vieux);
        neuf[29 * l + 39] = 2; neuf[0] = 3;
        assert_eq!(change(&neuf, &mut vieux, l), Some([0, 0, 40, 30])); assert_eq!(neuf, vieux);
    }
    #[test]
    fn repos_bouches_paupieres() {
        let d = std::env::temp_dir().join(format!("grv-film-{}", std::process::id()));
        for p in crate::perso::paquets() {
            for (cadrage, contour) in [(Cadrage::Entier, false), (Cadrage::Tete, true)] {
                let f = Film::new(cle(p.cle(), 180, cadrage, contour), p, &d);
                let r = f.noms.iter().position(|n| n == "repos").unwrap();
                assert!(!f.visible());
                assert_eq!(f.prepare(r, &|| true), Ok(false), "abandon");
                assert_eq!(f.prepare(r, &|| false), Ok(true));
                assert!(f.visible() && !f.complet());
                let mut t = Tampon::default();
                let mut vue = |yeux, bouche| { let mut o = vec![9; f.l * f.h]; assert!(f.compose(&Image { scene: r as u8, i: 7, yeux, bouche, avant: None }, false, &mut o, &mut t)); o };
                let base = vue(0, 0);
                let plein = base.iter().filter(|p| **p >> 24 > 200).count();
                assert!(plein > f.l * f.h / 8, "{} : {plein} points pleins sur {}", p.cle(), f.l * f.h);
                assert!(base.iter().all(|p| { let a = p >> 24; (p >> 16 & 255) <= a && (p >> 8 & 255) <= a && (p & 255) <= a }), "couleur déjà multipliée");
                for (y, b) in [(0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (2, 0)] { let n = vue(y, b).iter().zip(&base).filter(|(a, b)| a != b).count(); assert!(n > 15 && n < plein / 2, "{} yeux {y} bouche {b} : {n} points changés", p.cle()) }
                let deux = vue(2, 2).iter().zip(&base).filter(|(a, b)| a != b).count();
                assert!(deux > 40);
                assert!(Bande::ouvre(&f.dossier.join("repos.bin"), 3).is_none(), "mauvais nombre d'images refusé");
            }
        }
        let _ = std::fs::remove_dir_all(d);
    }
    /// Pour voir de ses yeux : VUES=dossier PERSO=evan SCENE=repos cargo test vues -- --ignored
    #[test]
    #[ignore]
    fn vues() {
        let v = |n: &str, d: &str| std::env::var(n).unwrap_or(d.into());
        let (o, perso, scene) = (PathBuf::from(v("VUES", "vues")), v("PERSO", "evan"), v("SCENE", "repos"));
        std::fs::create_dir_all(&o).unwrap();
        for (k, (cadrage, contour, h)) in [(Cadrage::Entier, false, 420), (Cadrage::Entier, true, 210), (Cadrage::Buste, false, 300), (Cadrage::Tete, true, 300)].into_iter().enumerate() {
            let f = Film::new(cle(&perso, h, cadrage, contour), crate::perso::paquet(&perso).unwrap(), &o.join("cache"));
            let s = f.noms.iter().position(|n| *n == scene).unwrap();
            let t0 = std::time::Instant::now();
            f.prepare(s, &|| false).unwrap();
            let (n, mut t, mut d) = (f.paquet.f.scenes[&scene].images, Tampon::default(), vec![0; f.l * f.h]);
            println!("{perso} {scene} {h}px : {n} images préparées en {:.1} s, {} Ko", t0.elapsed().as_secs_f32(), std::fs::metadata(f.dossier.join(format!("{scene}.bin"))).unwrap().len() / 1024);
            for (j, (yeux, bouche)) in [(0, 0), (1, 1), (2, 0), (0, 2), (0, 3), (2, 4)].into_iter().enumerate() {
                assert!(f.compose(&Image { scene: s as u8, i: (n * j / 6) as u16, yeux, bouche, avant: None }, j == 5, &mut d, &mut t));
                let px: Vec<u8> = d.iter().flat_map(|p| { let a = (p >> 24).max(1); [16, 8, 0, 24].map(|b| if b == 24 { (p >> 24) as u8 } else { ((p >> b & 255) * 255 / a).min(255) as u8 }) }).collect();
                let mut e = png::Encoder::new(File::create(o.join(format!("{perso}_{scene}_{k}_{j}.png"))).unwrap(), f.l as u32, f.h as u32);
                e.set_color(png::ColorType::Rgba); e.set_depth(png::BitDepth::Eight);
                e.write_header().unwrap().write_image_data(&px).unwrap();
            }
            let t0 = std::time::Instant::now();
            for i in 0..300 { f.compose(&Image { scene: s as u8, i: (i % n) as u16, yeux: 0, bouche: (i % 5) as u8, avant: None }, false, &mut d, &mut t); }
            println!("   montrer une image : {:.3} ms", t0.elapsed().as_secs_f32() * 1000.0 / 300.0);
        }
    }
}

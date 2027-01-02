//! Les persos dans les clips. Discord, NVIDIA, Medal… filment le jeu, pas ce qui est posé dessus : impossible d'y être sans rien injecter dans le jeu.
//! Alors on se souvient de ce que les persos ont montré (quelques nombres par image, aucun son), et quand un clip arrive sur le disque
//! on les remet à la même place, calés sur les voix qu'on entend dans le clip.
use crate::{film::{poids, Tampon}, peintre::{Allure, Pas, Peintre, Texte}, salon::Partage};
use std::{collections::{BTreeMap, VecDeque}, io::{Read, Write}, path::{Path, PathBuf}, process::{Child, Command, Stdio}, sync::Arc};

/// Ce qu'une fenêtre montrait : `coin` et `ech` sont en points de l'écran.
#[derive(Clone)]
pub struct Vue { pub a: Arc<Allure>, pub texte: Option<Arc<Texte>>, pub ech: f32, pub pas: Pas, pub coin: [i32; 2], pub alpha: u8 }

/// Douze minutes de souvenirs
pub const DUREE: f64 = 720.0;
/// Force du son, par tranches de 20 ms
const PAS_SON: f64 = 0.02;
const SONS: usize = (DUREE / PAS_SON) as usize;
#[derive(Default)]
pub struct Memoire { pub actif: bool, vues: VecDeque<(f64, u64, Option<Vue>)>, sons: [Vec<(u32, u8)>; 2] }
impl Memoire {
    pub fn vu(&mut self, t: f64, id: u64, v: impl FnOnce() -> Vue) { if self.actif { self.pousse((t, id, Some(v()))) } }
    pub fn parti(&mut self, t: f64, id: u64) { if self.actif { self.pousse((t, id, None)) } }
    fn pousse(&mut self, e: (f64, u64, Option<Vue>)) {
        let t = e.0;
        self.vues.push_back(e);
        // on oublie le trop vieux, sauf si c'est la dernière chose que quelqu'un a montrée
        while self.vues.front().is_some_and(|v| v.0 < t - DUREE) {
            let v = self.vues.pop_front().unwrap();
            if v.2.is_some() && !self.vues.iter().any(|w| w.1 == v.1) { self.vues.push_front(v); break }
        }
    }
    /// `qui` : 0 les autres, 1 moi. Seule la force du son est retenue.
    pub fn entend(&mut self, t: f64, qui: usize, son: &[i16]) {
        if !self.actif || son.is_empty() { return }
        let e = son.iter().map(|s| (*s as f32).powi(2)).sum::<f32>() / son.len() as f32;
        let n = ((10.0 * (e / 1.07e9 + 1e-9).log10() + 90.0).clamp(0.0, 90.0) * 2.0) as u8;
        let i = (t / PAS_SON) as usize;
        let b = &mut self.sons[qui];
        if b.is_empty() { b.resize(SONS, (u32::MAX, 0)) }
        let c = &mut b[i % SONS];
        *c = if c.0 == i as u32 { (c.0, c.1.max(n)) } else { (i as u32, n) };
    }
    pub fn oublie(&mut self) { self.vues.clear(); self.sons = Default::default() }
    /// Copie ce qui s'est passé entre deux instants.
    pub fn extrait(&self, t0: f64, t1: f64) -> Extrait {
        let mut avant: BTreeMap<u64, Option<Vue>> = BTreeMap::new();
        let mut vues = vec![];
        for (t, id, v) in &self.vues { if *t < t0 { avant.insert(*id, v.clone()); } else if *t <= t1 { vues.push((*t, *id, v.clone())) } }
        let debut = avant.into_iter().filter(|(_, v)| v.is_some()).map(|(id, v)| (t0, id, v));
        let n = ((t1 - t0) / PAS_SON) as usize;
        let i0 = (t0 / PAS_SON) as i64;
        let sons = [0, 1].map(|q| (0..n).map(|k| { let i = i0 + k as i64; self.sons[q].get((i.max(0) as usize) % SONS).filter(|c| i >= 0 && c.0 as i64 == i).map_or(0.0, |c| c.1 as f32 / 2.0) }).collect());
        Extrait { t0, vues: debut.chain(vues).collect(), sons }
    }
}
pub struct Extrait { pub t0: f64, pub vues: Vec<(f64, u64, Option<Vue>)>, pub sons: [Vec<f32>; 2] }
impl Extrait {
    /// Seulement ce qui se voit entre deux instants
    fn coupe(&self, t0: f64, t1: f64) -> Self {
        let mut avant: BTreeMap<u64, &Option<Vue>> = BTreeMap::new();
        for (_, id, v) in self.vues.iter().take_while(|v| v.0 < t0) { avant.insert(*id, v); }
        let debut = avant.into_iter().filter(|(_, v)| v.is_some()).map(|(id, v)| (t0, id, v.clone()));
        Self { t0, vues: debut.chain(self.vues.iter().filter(|v| v.0 >= t0 && v.0 <= t1).cloned()).collect(), sons: Default::default() }
    }
}

// ------------------------------------------------------------------------------------------------ ffmpeg
pub fn ffmpeg() -> Option<PathBuf> {
    let nom = if cfg!(windows) { "ffmpeg.exe" } else { "ffmpeg" };
    let ici = std::env::current_exe().ok().and_then(|e| e.parent().map(|d| d.join(nom)));
    ici.into_iter().chain([crate::config::dossier().join(nom)]).chain(std::env::var_os("PATH").iter().flat_map(|p| std::env::split_paths(p).map(|d| d.join(nom)).collect::<Vec<_>>())).find(|f| f.is_file())
}
fn lance(f: &Path, args: &[String]) -> Command {
    let mut c = Command::new(f);
    c.args(["-hide_banner", "-nostats"]).args(args).stdin(Stdio::null()).stdout(Stdio::piped()).stderr(Stdio::piped());
    // sans fenêtre noire, et seulement avec ce que le jeu n'utilise pas
    #[cfg(windows)] { use std::os::windows::process::CommandExt; c.creation_flags(0x0800_0000 | 0x40); }
    c
}
fn v(x: &[&str]) -> Vec<String> { x.iter().map(|s| s.to_string()).collect() }

#[derive(Debug, Clone, PartialEq)]
pub struct Fiche { pub duree: f64, pub l: usize, pub h: usize, pub ips: f64, pub debit: u32, pub sons: usize, pub pleine: bool, pub bt601: bool, pub hdr: bool, pub h264: bool }
/// Lit ce que `ffmpeg -i` raconte d'une vidéo.
fn fiche(t: &str) -> Option<Fiche> {
    let d = t.split("Duration: ").nth(1)?.split(',').next()?;
    let mut s = d.trim().split(':').map(|x| x.parse::<f64>().ok());
    let duree = s.next()?? * 3600.0 + s.next()?? * 60.0 + s.next()??;
    let vid = t.lines().find(|l| l.contains("Stream #") && l.contains("Video:") && !l.contains("attached pic"))?;
    let (l, h) = vid.split([' ', ',']).filter_map(|m| m.split_once('x')).find_map(|(a, b)| Some((a.parse().ok()?, b.parse().ok()?)).filter(|(a, b): &(usize, usize)| *a >= 64 && *b >= 64))?;
    let avant = |u: &str| vid.split(u).next().filter(|a| a.len() < vid.len()).and_then(|a| a.split([' ', ',']).next_back()).and_then(|x| x.parse::<f64>().ok());
    let total = t.split("bitrate: ").nth(1).and_then(|x| x.split(' ').next()).and_then(|x| x.parse::<f64>().ok());
    Some(Fiche { duree, l, h, ips: avant(" fps").unwrap_or(60.0), debit: avant(" kb/s").or(total).unwrap_or(12000.0) as u32, sons: t.lines().filter(|l| l.contains("Stream #") && l.contains("Audio:")).count(), pleine: vid.contains("(pc"), bt601: vid.contains("smpte170m") || vid.contains("bt470bg"), hdr: vid.contains("smpte2084") || vid.contains("arib-std-b67"), h264: vid.contains("Video: h264") })
}
fn sonde(f: &Path, clip: &Path) -> Result<Fiche, String> {
    let o = lance(f, &[v(&["-i"]), vec![clip.display().to_string()]].concat()).output().map_err(|e| e.to_string())?;
    fiche(&String::from_utf8_lossy(&o.stderr)).ok_or_else(|| "vidéo illisible".into())
}
/// Force du son du clip, dans la bande de la voix, par tranches de 20 ms : une liste par piste.
fn force(f: &Path, clip: &Path, pistes: usize) -> Vec<Vec<f32>> {
    (0..pistes.min(4)).filter_map(|k| {
        let mut e = lance(f, &[v(&["-v", "error", "-threads", "1", "-i"]), vec![clip.display().to_string()], v(&["-map", &format!("0:a:{k}"), "-ac", "1", "-ar", "8000", "-af", "aresample=async=1:first_pts=0,highpass=f=220,lowpass=f=3400", "-f", "s16le", "-"])].concat()).stderr(Stdio::null()).spawn().ok()?;
        let mut o = vec![];
        e.stdout.take()?.read_to_end(&mut o).ok()?;
        let _ = e.wait();
        Some(o.chunks_exact(320).map(|c| { let e = c.chunks_exact(2).map(|s| (i16::from_le_bytes([s[0], s[1]]) as f32).powi(2)).sum::<f32>() / 160.0; (10.0 * (e / 1.07e9 + 1e-9).log10() + 90.0).clamp(0.0, 90.0) }).collect())
    }).filter(|v: &Vec<f32>| v.len() > 50).collect()
}

// ------------------------------------------------------------------------------------------------ calage
/// Ce qui change dans un son (montées et descentes) plutôt que son niveau : un jeu bruyant par-dessus gêne moins.
fn relief(x: &[f32]) -> Vec<f32> {
    let p: Vec<f32> = x.iter().map(|v| (v - 30.0).max(0.0)).collect();
    let mut s = vec![0.0; p.len() + 1];
    for (i, v) in p.iter().enumerate() { s[i + 1] = s[i] + *v as f64 }
    (0..p.len()).map(|i| { let (a, b) = (i.saturating_sub(40), (i + 41).min(p.len())); p[i] - ((s[b] - s[a]) / (b - a) as f64) as f32 }).collect()
}
/// Où `clip` tombe dans `tout` : (décalage en tranches, ressemblance de 0 à 1, netteté : de combien ce décalage dépasse les autres).
/// `vers` : décalage attendu ; à ressemblance presque égale, le plus proche gagne. `autour` : ne cherche qu'à cette distance.
fn cale(tout: &[f32], clip: &[f32], vers: f64, autour: f64) -> Option<(f64, f32, f32)> {
    let (a, b) = (relief(tout), relief(clip));
    if b.len() < 50 || a.len() < b.len() + 2 { return None }
    let n = b.len();
    let eb: f64 = b.iter().map(|v| (*v as f64).powi(2)).sum();
    let mut ea = vec![0f64; a.len() + 1];
    for (i, v) in a.iter().enumerate() { ea[i + 1] = ea[i] + (*v as f64).powi(2) }
    if eb < 1.0 { return None }
    let r: Vec<f32> = (0..=a.len() - n).map(|d| { let e = ea[d + n] - ea[d]; if e < n as f64 * 0.5 { return 0.0 } let p: f32 = a[d..d + n].iter().zip(&b).map(|(x, y)| x * y).sum(); (p as f64 / (e * eb).sqrt()) as f32 }).collect();
    let note = |i: usize, m: f32| { let d = (i as f64 - vers).abs(); if d > autour { -1.0 } else { m * (1.0 - 0.25 * (d / 900.0).min(1.0)) as f32 } };
    let (i, m) = r.iter().enumerate().max_by(|a, b| note(a.0, *a.1).total_cmp(&note(b.0, *b.1))).map(|(i, m)| (i, *m))?;
    let loin: Vec<f32> = r.iter().enumerate().filter(|(k, _)| k.abs_diff(i) > 25).map(|(_, v)| *v).collect();
    let moy = loin.iter().sum::<f32>() / loin.len().max(1) as f32;
    let ecart = (loin.iter().map(|v| (v - moy).powi(2)).sum::<f32>() / loin.len().max(1) as f32).sqrt().max(0.01);
    // entre deux tranches : sommet de la parabole
    let fin = if i > 0 && i + 1 < r.len() { let (g, d) = (r[i - 1], r[i + 1]); let c = g - 2.0 * m + d; if c < -1e-6 { ((g - d) / (2.0 * c)).clamp(-0.5, 0.5) } else { 0.0 } } else { 0.0 };
    Some((i as f64 + fin as f64, m, (m - moy) / ecart))
}
/// Début du clip dans nos souvenirs. Sans voix reconnaissable : d'après l'heure du fichier.
fn debut(x: &Extrait, pistes: &[Vec<f32>], suppose: f64) -> (f64, bool) {
    let autres = &x.sons[0];
    let tous: Vec<f32> = autres.iter().zip(&x.sons[1]).map(|(a, b)| a.max(*b)).collect();
    let vers = (suppose - x.t0) / PAS_SON;
    // d'abord n'importe où ; si rien n'est net (jeu très fort), seulement autour de l'heure du fichier, où un petit signe suffit
    for (autour, r0, z0) in [(f64::MAX, 0.16, 5.0), (200.0, 0.06, 3.6)] {
        let mut mieux: Option<(f64, f32, f32)> = None;
        for p in pistes { for s in [autres, &tous, &x.sons[1]] { if let Some(c) = cale(s, p, vers, autour) { if mieux.is_none_or(|m| c.1 > m.1) { mieux = Some(c) } } } }
        if let Some((d, r, z)) = mieux { if (r > r0 && z > z0) || r > 0.75 { return (x.t0 + d * PAS_SON, true) } }
    }
    (suppose, false)
}

// ------------------------------------------------------------------------------------------------ dessin
/// La partie de l'écran que le clip montre, en points de l'écran : [x, y, largeur, hauteur], et l'écran où elle est.
#[derive(Clone, Debug, PartialEq)]
pub struct Zone { pub vue: [i32; 4], pub ecrans: Vec<[i32; 4]> }
impl Zone {
    /// Le clip a-t-il la forme de la fenêtre du jeu, ou celle de l'écran entier ?
    pub fn choisit(fenetre: [i32; 4], ecrans: &[[i32; 4]], l: usize, h: usize) -> Self {
        let c = l as f32 / h as f32;
        let forme = |z: &[i32; 4]| z[2] > 200 && z[3] > 150 && ((z[2] as f32 / z[3] as f32) / c - 1.0).abs() < 0.02;
        let centre = [fenetre[0] + fenetre[2] / 2, fenetre[1] + fenetre[3] / 2];
        let ecran = ecrans.iter().copied().find(|e| dedans(e, centre)).or(ecrans.first().copied()).unwrap_or([0, 0, l as i32, h as i32]);
        let vue = if forme(&fenetre) { fenetre } else if forme(&ecran) { ecran } else {
            // autre forme (4/3 étiré, bandes coupées…) : on garde la hauteur de l'écran
            let w = (ecran[3] as f32 * c) as i32; [ecran[0] + (ecran[2] - w) / 2, ecran[1], w, ecran[3]]
        };
        Self { vue, ecrans: ecrans.to_vec() }
    }
    /// Coin d'un perso : posé sur un autre écran que le jeu, il garde la même place dans l'image.
    fn place(&self, coin: [i32; 2], l: i32, h: i32) -> [f32; 2] {
        let pied = [coin[0] + l / 2, coin[1] + h - 4];
        let du_jeu = [self.vue[0] + self.vue[2] / 2, self.vue[1] + self.vue[3] / 2];
        let e = self.ecrans.iter().find(|e| dedans(e, pied));
        match e {
            Some(e) if !dedans(e, du_jeu) => { let k = [0, 1].map(|i| (pied[i] - e[i]) as f32 / e[i + 2] as f32); [k[0] * self.vue[2] as f32 - l as f32 / 2.0, k[1] * self.vue[3] as f32 - h as f32 + 4.0] }
            _ => [(coin[0] - self.vue[0]) as f32, (coin[1] - self.vue[1]) as f32],
        }
    }
}
fn dedans(e: &[i32; 4], p: [i32; 2]) -> bool { p[0] >= e[0] && p[1] >= e[1] && p[0] < e[0] + e[2] && p[1] < e[1] + e[3] }

struct Actif { vue: Vue, p: Peintre, px: Vec<u32>, l: usize, h: usize, neuf: bool }
/// Redessine les persos image par image, à la taille du clip.
struct Scene<'a> { x: &'a Extrait, zone: &'a Zone, k: f32, i: usize, la: BTreeMap<u64, Actif>, tampon: Tampon, cadre: [usize; 4], image: Vec<u32> }
impl<'a> Scene<'a> {
    /// `k` : points du clip par point d'écran
    fn new(x: &'a Extrait, zone: &'a Zone, k: f32, clip: (usize, usize), t0: f64, t1: f64) -> Option<Self> {
        // le plus petit rectangle qui contient tout le monde pendant le clip
        let mut r = [f32::MAX, f32::MAX, f32::MIN, f32::MIN];
        let mut tailles: BTreeMap<(usize, usize), (usize, usize)> = BTreeMap::new();
        let mut dernier: BTreeMap<u64, &Option<Vue>> = BTreeMap::new();
        let mut ajoute = |v: &Vue| {
            let (l, h) = *tailles.entry((Arc::as_ptr(&v.a) as usize, v.ech.to_bits() as usize)).or_insert_with(|| { let (l, h) = Peintre::new(&v.a).taille(&v.a); ((l as f32 * v.ech).round() as usize, (h as f32 * v.ech).round() as usize) });
            let (tl, th) = v.texte.as_ref().map_or((l, h), |t| (l.max(t.l), h + t.h));
            let p = zone.place(v.coin, tl as i32, th as i32);
            r = [r[0].min(p[0]), r[1].min(p[1]), r[2].max(p[0] + tl as f32), r[3].max(p[1] + th as f32)];
        };
        for (t, id, v) in &x.vues { if *t <= t0 { dernier.insert(*id, v); } else if *t <= t1 { if let Some(v) = v { ajoute(v) } } }
        for v in dernier.values().filter_map(|v| v.as_ref()) { ajoute(v) }
        let pair = |v: f32, m: usize| ((v * k).clamp(0.0, m as f32)) as usize & !1;
        if r[2] <= r[0] { return None }
        let (x0, y0) = (pair(r[0].floor(), clip.0), pair(r[1].floor(), clip.1));
        let (x1, y1) = ((pair(r[2].ceil() + 3.0 / k, clip.0)).min(clip.0 & !1), (pair(r[3].ceil() + 3.0 / k, clip.1)).min(clip.1 & !1));
        if x1 < x0 + 8 || y1 < y0 + 8 { return None }
        Some(Self { x, zone, k, i: 0, la: BTreeMap::new(), tampon: Tampon::default(), cadre: [x0, y0, x1 - x0, y1 - y0], image: vec![0; (x1 - x0) * (y1 - y0)] })
    }
    /// Avance jusqu'à l'instant `t` ; vrai si l'image a changé.
    fn avance(&mut self, t: f64) -> bool {
        let mut change = false;
        while let Some((_, id, v)) = self.x.vues.get(self.i).filter(|e| e.0 <= t) {
            self.i += 1;
            match v {
                None => change |= self.la.remove(id).is_some(),
                Some(v) => {
                    let a = self.la.entry(*id).or_insert_with(|| Actif { p: Peintre::new(&v.a), vue: v.clone(), px: vec![], l: 0, h: 0, neuf: true });
                    if !Arc::ptr_eq(&a.vue.a, &v.a) { let (x, y) = (&a.vue.a, &v.a); if x.corps.cle() != y.corps.cle() || x.tenue != y.tenue || x.miroir != y.miroir { a.p = Peintre::new(&v.a) } else { a.p.grave(&v.a) } }
                    a.vue = v.clone();
                    a.neuf = true;
                    // le feu et les objets avancent à chaque image montrée, pas une fois sur deux
                    if a.p.habit.as_ref().is_some_and(|h| h.vit()) { Self::peins(a, self.k, &mut self.tampon) }
                }
            }
        }
        for a in self.la.values_mut().filter(|a| a.neuf) { Self::peins(a, self.k, &mut self.tampon); change = true; a.neuf = false }
        if !change { return false }
        self.image.fill(0);
        let [x0, y0, l, h] = self.cadre;
        for a in self.la.values() {
            let t = a.vue.texte.as_ref();
            let (ll, hh) = ((a.l as f32 / self.k).round() as i32, (a.h as f32 / self.k).round() as i32);
            let (tl, th) = t.map_or((ll, hh), |t| (ll.max(t.l as i32), hh + t.h as i32));
            let p = self.zone.place(a.vue.coin, tl, th);
            let pose = |px: &[u32], pl: usize, ph: usize, x: f32, y: f32, d: &mut [u32]| {
                let (ox, oy) = ((x * self.k).round() as i32 - x0 as i32, (y * self.k).round() as i32 - y0 as i32);
                for j in 0..ph as i32 { let Some(y) = Some(oy + j).filter(|y| *y >= 0 && *y < h as i32) else { continue }; for i in 0..pl as i32 {
                    let x = ox + i; if x < 0 || x >= l as i32 { continue }
                    let s = px[j as usize * pl + i as usize]; if s == 0 { continue }
                    let d = &mut d[y as usize * l + x as usize];
                    let (q, r) = (a.vue.alpha as u32, 255 - (s >> 24) * a.vue.alpha as u32 / 255);
                    let m = |k: u32| (((s >> k & 255) * q + (*d >> k & 255) * r + 127) / 255).min(255);
                    *d = m(24) << 24 | m(16) << 16 | m(8) << 8 | m(0);
                } }
            };
            pose(&a.px, a.l, a.h, p[0] + (tl - ll) as f32 / 2.0, p[1], &mut self.image);
            if let Some(t) = t { let (px, l, h) = reduit(&t.px, t.l, t.h, self.k); pose(&px, l, h, p[0] + (tl - t.l as i32) as f32 / 2.0, p[1] + hh as f32, &mut self.image) }
        }
        true
    }
    fn peins(a: &mut Actif, k: f32, tampon: &mut Tampon) {
        let (l, h) = a.p.taille(&a.vue.a);
        if let Some(px) = a.p.image(&a.vue.a, &a.vue.pas, tampon) { (a.px, a.l, a.h) = reduit(px, l, h, k * a.vue.ech) }
    }
}
/// Change la taille d'une image (couleur déjà multipliée par la transparence).
fn reduit(px: &[u32], l: usize, h: usize, k: f32) -> (Vec<u32>, usize, usize) {
    let (w, g) = (((l as f32 * k).round() as usize).max(1), ((h as f32 * k).round() as usize).max(1));
    if (w, g) == (l, h) { return (px.to_vec(), l, h) }
    let (px_, py) = (poids(0.0, l, l as f32 / w as f32, w), poids(0.0, h, h as f32 / g as f32, g));
    let mut m = vec![[0f32; 4]; w * h];
    for y in 0..h { for (x, (a, p)) in px_.iter().enumerate() { let mut o = [0f32; 4]; for (i, q) in p.iter().enumerate() { let s = px[y * l + (a + i).min(l - 1)]; if s != 0 { for c in 0..4 { o[c] += (s >> (8 * c) & 255) as f32 * q } } } m[y * w + x] = o } }
    let mut d = vec![0u32; w * g];
    for (y, (a, p)) in py.iter().enumerate() { for x in 0..w { let mut o = [0f32; 4]; for (i, q) in p.iter().enumerate() { let s = &m[(a + i).min(h - 1) * w + x]; for c in 0..4 { o[c] += s[c] * q } } d[y * w + x] = crate::film::range(&o) } }
    (d, w, g)
}

// ------------------------------------------------------------------------------------------------ montage
#[derive(Clone, Debug, PartialEq)]
pub enum Fin { Fait { fichier: PathBuf, cale: bool }, DejaVisibles, Personne }

/// Le premier encodeur qui marche vraiment sur ce PC (carte graphique d'abord : le processeur reste au jeu).
fn encodeur(f: &Path) -> &'static str {
    static E: std::sync::OnceLock<&'static str> = std::sync::OnceLock::new();
    E.get_or_init(|| ["h264_nvenc", "h264_amf", "h264_qsv"].into_iter().find(|e| lance(f, &v(&["-v", "error", "-f", "lavfi", "-i", "color=black:s=640x360:r=30:d=0.3", "-pix_fmt", "yuv420p", "-c:v", e, "-f", "null", "-"])).stdout(Stdio::null()).stderr(Stdio::null()).status().is_ok_and(|s| s.success())).unwrap_or("libx264"))
}

/// Remet les persos dans `clip`. `suppose` : début du clip d'après l'heure du fichier. Écrit dans `sortie`.
pub fn monte(f: &Path, clip: &Path, sortie: &Path, x: &Extrait, zone: impl Fn(usize, usize) -> Zone, suppose: f64, fiche: &Fiche, avance: impl Fn(f32)) -> Result<Fin, String> {
    let (t0, sur) = debut(x, &force(f, clip, fiche.sons), suppose);
    let x = &x.coupe(t0 - 2.0, t0 + fiche.duree + 0.5);
    let z = zone(fiche.l, fiche.h);
    let k = fiche.h as f32 / z.vue[3] as f32;
    let t1 = t0 + fiche.duree;
    let Some(mut s) = Scene::new(x, &z, k, (fiche.l, fiche.h), t0, t1) else { return Ok(Fin::Personne) };
    let [x0, y0, l, h] = s.cadre;
    if deja_la(f, clip, x, &z, k, fiche, t0) { return Ok(Fin::DejaVisibles) }
    let e = encodeur(f);
    let b = (fiche.debit as f32 * if fiche.h264 { 1.1 } else { 1.7 }) as u32;
    let fils = (std::thread::available_parallelism().map_or(2, |n| n.get()) / 2).clamp(1, 4).to_string();
    let (debit, max, tampon) = (format!("{b}k"), format!("{}k", b * 3 / 2), format!("{}k", b * 2));
    let mut a = v(&["-v", "error", "-y", "-threads", &fils, "-i"]);
    a.push(clip.display().to_string());
    a.extend(v(&["-f", "rawvideo", "-pix_fmt", "bgra", "-s", &format!("{l}x{h}"), "-framerate", "30", "-i", "pipe:0", "-filter_complex",
        &format!("[1:v]scale=out_color_matrix={}:out_range={},format=yuva420p[p];[0:v:0][p]overlay={x0}:{y0}:eof_action=pass:format=yuv420[v]", if fiche.bt601 { "bt601" } else { "bt709" }, if fiche.pleine { "pc" } else { "tv" }),
        "-map", "[v]", "-map", "0:a?", "-c:a", "copy", "-map_metadata", "0", "-fps_mode", "passthrough", "-c:v", e]));
    a.extend(match e {
        "h264_nvenc" => v(&["-preset", "p5", "-rc", "vbr", "-cq", "20", "-b:v", &debit, "-maxrate", &max, "-bufsize", &tampon]),
        "h264_amf" => v(&["-quality", "quality", "-rc", "vbr_peak", "-b:v", &debit, "-maxrate", &max, "-bufsize", &tampon]),
        "h264_qsv" => v(&["-preset", "slow", "-b:v", &debit, "-maxrate", &max, "-bufsize", &tampon]),
        _ => v(&["-preset", "veryfast", "-crf", "19", "-maxrate", &max, "-bufsize", &tampon, "-threads", &fils]),
    });
    a.push(sortie.display().to_string());
    let mut p: Child = lance(f, &a).stdin(Stdio::piped()).stdout(Stdio::null()).spawn().map_err(|e| e.to_string())?;
    let mut entree = p.stdin.take().ok_or("ffmpeg")?;
    let mut err = p.stderr.take().ok_or("ffmpeg")?;
    let lit = std::thread::spawn(move || { let mut s = String::new(); let _ = err.read_to_string(&mut s); s });
    // un peu d'élan : les flammes brûlent déjà quand le clip commence
    s.avance(t0);
    let (n, mut o) = ((fiche.duree * 30.0).ceil() as usize + 1, vec![0u8; l * h * 4]);
    for i in 0..n {
        if s.avance(t0 + i as f64 / 30.0 + 0.004) || i == 0 {
            // ffmpeg veut la couleur sans la transparence dedans
            for (o, p) in o.chunks_exact_mut(4).zip(&s.image) { let a = p >> 24; if a == 0 { o.fill(0) } else { let m = |k: u32| (((p >> k & 255) * 255 + a / 2) / a).min(255) as u8; o.copy_from_slice(&[m(0), m(8), m(16), a as u8]) } }
        }
        if entree.write_all(&o).is_err() { break }
        if i % 30 == 0 { avance(i as f32 / n as f32) }
    }
    drop(entree);
    let st = p.wait().map_err(|e| e.to_string())?;
    let m = lit.join().unwrap_or_default();
    if !st.success() { let _ = std::fs::remove_file(sortie); return Err(m.lines().last().unwrap_or("ffmpeg a échoué").chars().take(300).collect()) }
    if let Err(e) = garde_etiquettes(clip, sortie) { eprintln!("étiquettes : {e}") }
    Ok(Fin::Fait { fichier: sortie.into(), cale: sur })
}

/// Le clip filmait tout l'écran : les persos y sont déjà ? On compare quelques images avec ce qu'on dessinerait.
fn deja_la(f: &Path, clip: &Path, x: &Extrait, z: &Zone, k: f32, fiche: &Fiche, t0: f64) -> bool {
    let (mut vus, mut total) = (0, 0);
    for q in [0.15, 0.4, 0.65, 0.9] {
        let t = fiche.duree * q;
        let x = &x.coupe(t0 + t - 1.0, t0 + t);
        let Some(mut s) = Scene::new(x, z, k, (fiche.l, fiche.h), t0 + t - 1.0, t0 + t) else { continue };
        s.avance(t0 + t);
        let [x0, y0, l, h] = s.cadre;
        let Ok(o) = lance(f, &[v(&["-v", "error", "-ss", &format!("{t:.3}"), "-i"]), vec![clip.display().to_string()], v(&["-frames:v", "1", "-vf", &format!("crop={l}:{h}:{x0}:{y0}"), "-f", "rawvideo", "-pix_fmt", "bgra", "-"])].concat()).stderr(Stdio::null()).output() else { continue };
        if o.stdout.len() < l * h * 4 { continue }
        let (mut n, mut som) = (0f64, [[0f64; 5]; 3]);
        for (p, c) in s.image.iter().zip(o.stdout.chunks_exact(4)).filter(|(p, _)| *p >> 24 > 250) {
            n += 1.0;
            for k in 0..3 { let (a, b) = ((p >> (8 * k) & 255) as f64, c[k] as f64); let s = &mut som[k]; s[0] += a; s[1] += b; s[2] += a * a; s[3] += b * b; s[4] += a * b }
        }
        if n < 200.0 { continue }
        total += 1;
        let r = som.iter().map(|s| { let (va, vb) = (s[2] / n - (s[0] / n).powi(2), s[3] / n - (s[1] / n).powi(2)); (s[4] / n - s[0] / n * s[1] / n) / (va * vb).sqrt().max(1e-6) }).sum::<f64>() / 3.0;
        vus += (r > 0.7) as u32;
    }
    total > 0 && vus * 2 > total
}

// ------------------------------------------------------------------------------------------------ étiquettes des clips (Discord range les siennes dans le fichier)
fn boites(o: &[u8]) -> Vec<(usize, usize, [u8; 4])> {
    let (mut i, mut r) = (0usize, vec![]);
    while i + 8 <= o.len() {
        let n = u32::from_be_bytes(o[i..i + 4].try_into().unwrap()) as usize;
        let t: [u8; 4] = o[i + 4..i + 8].try_into().unwrap();
        let n = match n { 0 => o.len() - i, 1 if i + 16 <= o.len() => u64::from_be_bytes(o[i + 8..i + 16].try_into().unwrap()) as usize, n => n };
        if n < 8 || i + n > o.len() { break }
        r.push((i, n, t));
        i += n;
    }
    r
}
/// Recopie dans le nouveau fichier les morceaux que ffmpeg ne connaît pas, à la fin : rien d'autre ne bouge.
fn garde_etiquettes(de: &Path, vers: &Path) -> std::io::Result<()> {
    if !vers.extension().is_some_and(|e| e.eq_ignore_ascii_case("mp4") || e.eq_ignore_ascii_case("mov")) { return Ok(()) }
    let (mut f, mut i, mut garde) = (std::fs::File::open(de)?, 0u64, vec![]);
    use std::io::{Seek, SeekFrom};
    let (total, mut moov) = (f.metadata()?.len(), vec![]);
    while i + 8 <= total {
        let mut e = [0u8; 16];
        f.seek(SeekFrom::Start(i))?;
        let lus = f.read(&mut e)?;
        if lus < 8 { break }
        let n = match u32::from_be_bytes(e[..4].try_into().unwrap()) as u64 { 0 => total - i, 1 => u64::from_be_bytes(e[8..].try_into().unwrap()), n => n };
        if n < 8 || i + n > total { break }
        let t: [u8; 4] = e[4..8].try_into().unwrap();
        if n < 8 << 20 && (&t == b"moov" || ![b"ftyp", b"mdat", b"free", b"skip", b"wide", b"moof", b"sidx", b"mfra", b"styp"].contains(&&t)) {
            let mut b = vec![0; n as usize]; f.seek(SeekFrom::Start(i))?; f.read_exact(&mut b)?;
            if &t == b"moov" { moov = b } else { garde.extend(b) }
        }
        i += n;
    }
    // dans « moov », seules les étiquettes nous intéressent
    let mut dedans = vec![];
    if moov.len() > 8 { for (a, n, t) in boites(&moov[8..]) { if ![b"mvhd", b"trak", b"iods", b"mvex"].contains(&&t) { dedans.extend_from_slice(&moov[8 + a..8 + a + n]) } } }
    if garde.is_empty() && dedans.is_empty() { return Ok(()) }
    let mut g = std::fs::OpenOptions::new().read(true).write(true).open(vers)?;
    let total = g.metadata()?.len();
    // ffmpeg écrit « moov » en dernier : on peut l'allonger sans rien décaler
    let (mut i, mut ou) = (0u64, None);
    while i + 8 <= total {
        let mut e = [0u8; 16]; g.seek(SeekFrom::Start(i))?; let _ = g.read(&mut e)?;
        let n = match u32::from_be_bytes(e[..4].try_into().unwrap()) as u64 { 0 => total - i, 1 => u64::from_be_bytes(e[8..].try_into().unwrap()), n => n };
        if n < 8 { break }
        if &e[4..8] == b"moov" && i + n == total { ou = Some((i, n)) }
        i += n;
    }
    if let (Some((i, n)), false) = (ou, dedans.is_empty()) {
        let mut m = vec![0; n as usize]; g.seek(SeekFrom::Start(i))?; g.read_exact(&mut m)?;
        let mut neuf = vec![0u8; 8];
        for (a, n, t) in boites(&m[8..]) { if &t != b"udta" && &t != b"meta" { neuf.extend_from_slice(&m[8 + a..8 + a + n]) } }
        neuf.extend(&dedans);
        let n = neuf.len() as u32; neuf[..4].copy_from_slice(&n.to_be_bytes()); neuf[4..8].copy_from_slice(b"moov");
        g.seek(SeekFrom::Start(i))?; g.write_all(&neuf)?; g.set_len(i + neuf.len() as u64)?;
    }
    g.seek(SeekFrom::End(0))?;
    g.write_all(&garde)
}

// ------------------------------------------------------------------------------------------------ du clip qui arrive au clip prêt
#[derive(Clone, Copy, serde::Serialize, serde::Deserialize, PartialEq, Debug, Default)]
#[serde(rename_all = "lowercase")]
pub enum Moment { #[default] Apres, Aussitot }
#[derive(Clone, serde::Serialize, serde::Deserialize, PartialEq, Debug)]
#[serde(default)]
pub struct Reglages { pub actif: bool, /// met le nouveau clip à la place de l'ancien (gardé dans un dossier à côté)
    pub remplace: bool, pub quand: Moment, /// dossiers à surveiller en plus de « Vidéos »
    pub dossiers: Vec<String> }
impl Default for Reglages { fn default() -> Self { Self { actif: true, remplace: false, quand: Moment::Apres, dossiers: vec![] } } }

/// Ce que la page montre de chaque clip
#[derive(Clone, serde::Serialize, Default)]
pub struct Etat { pub nom: String, pub etat: String, pub avance: f32, pub sorte: &'static str, #[serde(skip)] pub fichier: PathBuf }
const SUFFIXE: &str = " (avec les persos)";
const ORIGINAUX: &str = "Sans les persos";

/// Une vidéo que quelqu'un vient d'enregistrer, et pas une des nôtres ?
fn interesse(f: &Path) -> bool {
    f.extension().and_then(|e| e.to_str()).is_some_and(|e| ["mp4", "mkv", "mov", "webm"].contains(&e.to_ascii_lowercase().as_str()))
        && !f.file_stem().is_some_and(|s| s.to_string_lossy().ends_with(SUFFIXE))
        && !f.components().any(|c| c.as_os_str() == ORIGINAUX)
}
pub fn dossiers(c: &Reglages) -> Vec<PathBuf> { let mut v = crate::systeme::dossiers_videos(); for d in &c.dossiers { let d = PathBuf::from(d); if d.is_absolute() && !v.iter().any(|x| d.starts_with(x)) { v.push(d) } } v.retain(|d| d.is_dir()); v }

struct Attente { f: PathBuf, n: usize, vu: f64, taille: u64, calme: f64, fenetre: [i32; 4], ecrans: Vec<[i32; 4]>, pret: Option<(Extrait, Fiche, f64)>, essais: u32 }
/// Surveille les dossiers et s'occupe des clips un par un. Ne fait rien du tout tant qu'aucun clip n'arrive.
pub fn tourne(p: Arc<Partage>) {
    let (tx, rx) = std::sync::mpsc::channel::<PathBuf>();
    let (mut guettes, mut file, mut faits): (Vec<PathBuf>, Vec<Attente>, Vec<PathBuf>) = Default::default();
    let mut en_cours: Option<std::thread::JoinHandle<Option<PathBuf>>> = None;
    let dit = |p: &Partage, n: usize, sorte: &'static str, t: &str| { if let Some(e) = p.clips.lock().get_mut(n) { (e.sorte, e.etat) = (sorte, t.into()) } };
    while !p.fin.load(std::sync::atomic::Ordering::Relaxed) {
        let c = p.config.lock().clips.clone();
        let outil = ffmpeg();
        let actif = c.actif && outil.is_some();
        { let mut m = p.memoire.lock(); if m.actif && !actif { m.oublie() } m.actif = actif }
        if actif { for d in dossiers(&c) { if !guettes.contains(&d) { p.note(format!("clips : je surveille {}", d.display())); crate::systeme::guette(d.clone(), tx.clone()); guettes.push(d) } } }
        let recu = rx.recv_timeout(std::time::Duration::from_millis(if file.is_empty() && en_cours.is_none() { 2000 } else { 400 })).ok();
        for f in recu.into_iter().chain(rx.try_iter()) {
            if !actif || !interesse(&f) || faits.contains(&f) || file.iter().any(|a| a.f == f) || crate::systeme::telecharge(&f) { continue }
            let mut l = p.clips.lock();
            l.push(Etat { nom: f.file_name().map_or(String::new(), |n| n.to_string_lossy().into()), etat: "Enregistrement en cours…".into(), avance: 0.0, sorte: "attend", fichier: f.clone() });
            file.push(Attente { f, n: l.len() - 1, vu: p.t(), taille: 0, calme: p.t(), fenetre: crate::systeme::premier_plan(), ecrans: crate::systeme::ecrans(), pret: None, essais: 0 });
        }
        let Some(outil) = outil else { continue };
        file.retain_mut(|a| {
            if a.pret.is_some() { return true }
            let t = p.t();
            let Ok(m) = std::fs::metadata(&a.f) else { dit(&p, a.n, "non", "Le fichier a disparu"); return t - a.vu < 3.0 };
            if m.len() != a.taille { (a.taille, a.calme) = (m.len(), t); return true }
            if t - a.calme < 1.5 || a.taille == 0 { return t - a.vu < 7200.0 }
            // plus personne n'écrit dedans ?
            if std::fs::File::open(&a.f).is_err() { return true }
            let fiche = match sonde(&outil, &a.f) { Ok(f) => f, Err(e) => { a.essais += 1; a.calme = t; if a.essais > 12 { dit(&p, a.n, "non", &e); return false } return true } };
            let refuse = if fiche.duree > DUREE - 40.0 { "Trop long : 11 minutes au plus" } else if fiche.hdr { "Vidéo HDR : pas encore géré" } else if fiche.duree < 0.5 { "Trop court" } else { "" };
            if !refuse.is_empty() { dit(&p, a.n, "non", refuse); return false }
            // l'heure du fichier : la fin du clip (« garder les 30 dernières secondes ») ou son début (enregistrement normal)
            let maintenant = std::time::SystemTime::now();
            let age = |x: std::io::Result<std::time::SystemTime>| x.ok().and_then(|x| maintenant.duration_since(x).ok()).map_or(0.0, |d| d.as_secs_f64());
            let (cree, ecrit) = (t - age(m.created()), t - age(m.modified()));
            if ecrit < cree - 5.0 { dit(&p, a.n, "non", "Vieille vidéo copiée"); return false }
            let suppose = if ecrit - cree > fiche.duree * 0.8 && fiche.duree > 2.0 { cree } else { cree - fiche.duree };
            let x = p.memoire.lock().extrait((suppose - 25.0).min(t - fiche.duree - 45.0).max(0.0), t + 0.5);
            if x.vues.iter().all(|v| v.2.is_none()) { dit(&p, a.n, "rien", "Aucun perso à ce moment-là"); return false }
            a.pret = Some((x, fiche, suppose));
            dit(&p, a.n, "attend", "En attente : je m'en occupe dès que tu n'es plus en plein jeu");
            true
        });
        if en_cours.as_ref().is_some_and(|h| h.is_finished()) { if let Ok(Some(f)) = en_cours.take().unwrap().join() { faits.push(f); if faits.len() > 40 { faits.remove(0); } } }
        if en_cours.is_none() && (c.quand == Moment::Aussitot || !crate::systeme::en_jeu()) {
            if let Some(i) = file.iter().position(|a| a.pret.is_some()) {
                let a = file.remove(i);
                // le nouveau fichier portera peut-être ce nom : ce n'est pas un nouveau clip
                if c.remplace { faits.push(a.f.clone()) }
                let (q, remplace) = (p.clone(), c.remplace);
                dit(&p, a.n, "cours", "Montage…");
                en_cours = std::thread::Builder::new().name("clip".into()).spawn(move || { crate::systeme::fil_discret(); traite(&q, &outil, a, remplace) }).ok();
            }
        }
    }
}
fn traite(p: &Partage, outil: &Path, a: Attente, remplace: bool) -> Option<PathBuf> {
    let (x, fiche, suppose) = a.pret?;
    let ext = a.f.extension().map_or("mp4".into(), |e| e.to_string_lossy().to_string());
    let brouillon = crate::config::dossier().join(format!("clip-en-cours.{ext}"));
    let pose = |f: &dyn Fn(&mut Etat)| if let Some(e) = p.clips.lock().get_mut(a.n) { f(e) };
    let r = monte(outil, &a.f, &brouillon, &x, |l, h| Zone::choisit(a.fenetre, &a.ecrans, l, h), suppose, &fiche, |q| pose(&|e| e.avance = q));
    let r = r.and_then(|r| match r {
        Fin::Fait { cale, .. } => range_clip(&a.f, &brouillon, &ext, remplace).map(|f| (Some(f), cale)),
        Fin::DejaVisibles => { pose(&|e| (e.sorte, e.etat) = ("fait", "Les persos y étaient déjà".into())); Ok((None, true)) }
        Fin::Personne => { pose(&|e| (e.sorte, e.etat) = ("rien", "Aucun perso à ce moment-là".into())); Ok((None, true)) }
    });
    let _ = std::fs::remove_file(&brouillon);
    match r {
        Ok((Some(f), cale)) => {
            pose(&|e| { (e.sorte, e.avance, e.fichier) = ("fait", 1.0, f.clone()); e.etat = if cale { "Prêt, calé sur les voix".into() } else { "Prêt (aucune voix dans le clip : calé sur l'heure du fichier)".into() } });
            p.note(format!("clip prêt : {} ({})", f.display(), if cale { "calé sur les voix" } else { "calé sur l'heure" }));
            *p.annonce.lock() = Some((format!("Les persos sont dans ton clip : {}", f.file_name().map_or(String::new(), |n| n.to_string_lossy().into())), f.clone()));
            p.reveille();
            Some(f)
        }
        Ok((None, _)) => None,
        Err(e) => { p.note(format!("clip {} : {e}", a.f.display())); pose(&|x| (x.sorte, x.etat) = ("non", format!("Raté : {e}"))); None }
    }
}
fn deplace(de: &Path, vers: &Path) -> std::io::Result<()> { std::fs::rename(de, vers).or_else(|_| std::fs::copy(de, vers).and_then(|_| std::fs::remove_file(de))) }
/// Range le clip fini : à côté de l'original, ou à sa place (l'original est gardé dans « Sans les persos »).
fn range_clip(clip: &Path, neuf: &Path, ext: &str, remplace: bool) -> Result<PathBuf, String> {
    let (d, nom) = (clip.parent().ok_or("dossier")?, clip.file_stem().ok_or("nom")?.to_string_lossy().to_string());
    if remplace {
        let garde = d.join(ORIGINAUX);
        let _ = std::fs::create_dir_all(&garde);
        let vieux = garde.join(clip.file_name().ok_or("nom")?);
        if !vieux.exists() && std::fs::rename(clip, &vieux).is_ok() {
            return match deplace(neuf, clip) { Ok(()) => Ok(clip.into()), Err(e) => { let _ = std::fs::rename(&vieux, clip); Err(e.to_string()) } }
        }
    }
    let libre = (0..).map(|i| d.join(if i == 0 { format!("{nom}{SUFFIXE}.{ext}") } else { format!("{nom} {}{SUFFIXE}.{ext}", i + 1) })).find(|f| !f.exists()).unwrap();
    deplace(neuf, &libre).map_err(|e| e.to_string())?;
    Ok(libre)
}

#[cfg(test)]
mod essais {
    use super::*;
    use crate::{film::Film, habit::Tenue, peintre::Corps, perso::{Cadrage, Cle}};
    use marionnette::joue::Joue;
    fn sortie(d: &str) -> PathBuf { let d = std::env::var_os(d).map(PathBuf::from).unwrap_or_else(|| std::env::temp_dir().join(format!("grv-clips-{}", std::process::id()))); std::fs::create_dir_all(&d).unwrap(); d }
    fn voix_fabriquee(n: usize, f: f32) -> Vec<f32> { (0..n).map(|i| { let t = i as f32 / 16000.0; let f0 = f + 18.0 * (t * 9.0).sin(); let s: f32 = (1..14).map(|k| (t * f0 * k as f32 * 6.283).sin() / (k as f32).sqrt() * if (k as f32 * f0 - 600.0).abs() < 300.0 { 2.0 } else { 0.7 }).sum(); s * 1400.0 * (0.5 + 0.5 * (t * (21.0 + 9.0 * (t * 0.7).sin())).sin()).powi(2) }).collect() }
    fn lit_wav(f: &Path) -> Vec<f32> { let o = Command::new("ffmpeg").args(["-v", "error", "-i"]).arg(f).args(["-ac", "1", "-ar", "16000", "-f", "s16le", "-"]).output().unwrap().stdout; o.chunks_exact(2).map(|c| i16::from_le_bytes([c[0], c[1]]) as f32).collect() }
    fn hasard(g: &mut u32) -> f32 { *g ^= *g << 13; *g ^= *g >> 17; *g ^= *g << 5; *g as f32 / u32::MAX as f32 }
    /// Une conversation de `s` secondes : chacun son tour, avec des silences (vraies voix si SONS est donné).
    fn conversation(s: usize, gens: usize, g: &mut u32) -> Vec<Vec<f32>> {
        let n = s * 16000;
        let voix: Vec<Vec<f32>> = match std::env::var_os("SONS") {
            Some(d) => { let mut v: Vec<_> = std::fs::read_dir(d).unwrap().flatten().map(|f| f.path()).filter(|f| { let n = f.file_name().unwrap().to_string_lossy().to_string(); n.starts_with("voix__") || n.starts_with("cri__") }).collect(); v.sort(); v.iter().map(|f| lit_wav(f)).collect() }
            None => (0..6).map(|k| voix_fabriquee(16000 * (2 + k % 3), 100.0 + 25.0 * k as f32)).collect(),
        };
        let mut p = vec![vec![0f32; n]; gens];
        let mut t = 16000;
        while t < n {
            let (q, v) = ((hasard(g) * gens as f32) as usize % gens, &voix[(hasard(g) * voix.len() as f32) as usize % voix.len()]);
            let (d, l) = ((hasard(g) * v.len() as f32 * 0.5) as usize, ((0.6 + hasard(g) * 3.5) * 16000.0) as usize);
            for i in 0..l.min(v.len() - d).min(n - t) { p[q][t + i] += v[d + i] }
            t += l.min(v.len() - d) + (hasard(g) * 1.2 * 16000.0) as usize;
        }
        p
    }
    fn wav(f: &Path, x: &[f32]) { let b: Vec<u8> = x.iter().flat_map(|v| (v.clamp(-32000.0, 32000.0) as i16).to_le_bytes()).collect(); let mut c = Command::new("ffmpeg").args(["-v", "error", "-y", "-f", "s16le", "-ar", "16000", "-ac", "1", "-i", "-"]).arg(f).stdin(Stdio::piped()).spawn().unwrap(); c.stdin.take().unwrap().write_all(&b).unwrap(); assert!(c.wait().unwrap().success()) }
    fn souvenirs(p: &[Vec<f32>]) -> Memoire { let mut m = Memoire { actif: true, ..Default::default() }; for (q, x) in p.iter().enumerate() { for (i, c) in x.chunks(320).enumerate() { if c.iter().any(|v| *v != 0.0) { m.entend(100.0 + i as f64 * 0.02, (q == 0) as usize, &c.iter().map(|v| *v as i16).collect::<Vec<_>>()) } } } m }

    #[test]
    fn lit_ce_que_dit_ffmpeg() {
        let t = "Input #0, mov,mp4, from 'a.mp4':\n  Duration: 00:01:02.50, start: 0.000000, bitrate: 9123 kb/s\n  Stream #0:0[0x1](und): Video: h264 (High) (avc1 / 0x31637661), yuv420p(tv, bt709, progressive), 2560x1440 [SAR 1:1 DAR 16:9], 8899 kb/s, 59.94 fps, 60 tbr (default)\n  Stream #0:1[0x2](und): Audio: aac (LC), 48000 Hz, stereo, fltp, 160 kb/s\n  Stream #0:2: Audio: aac\n";
        assert_eq!(fiche(t), Some(Fiche { duree: 62.5, l: 2560, h: 1440, ips: 59.94, debit: 8899, sons: 2, pleine: false, bt601: false, hdr: false, h264: true }));
        assert_eq!(fiche("rien"), None);
    }
    #[test]
    fn bon_morceau_d_ecran() {
        let e = [[0, 0, 2560, 1440], [2560, 0, 1920, 1080]];
        assert_eq!(Zone::choisit([0, 0, 2560, 1440], &e, 1920, 1080).vue, e[0]);
        assert_eq!(Zone::choisit([300, 200, 1280, 960], &e, 1280, 960).vue, [300, 200, 1280, 960]);
        let z = Zone::choisit([2560, 0, 1920, 1080], &e, 1920, 1080);
        assert_eq!(z.vue, e[1]);
        // perso en bas à droite de l'autre écran : en bas à droite du clip
        let p = z.place([2260, 1140], 300, 300); assert!((p[0] + 150.0 - 2410.0 / 2560.0 * 1920.0).abs() < 2.0 && (p[1] + 300.0 - 1080.0).abs() < 5.0, "{p:?}");
        assert!(interesse(Path::new("/v/Jeu 2024.mp4")) && !interesse(Path::new("/v/Jeu (avec les persos).mp4")) && !interesse(Path::new("/v/Sans les persos/Jeu.mp4")) && !interesse(Path::new("/v/a.png")));
    }
    /// JEU=musique.wav SONS=dossier : sur combien de clips on retrouve le bon instant, selon le bruit du jeu.
    #[test]
    #[ignore]
    fn mesure_le_calage() {
        let d = sortie("SORTIE"); let mut g = 7u32;
        let jeu = lit_wav(Path::new(&std::env::var("JEU").unwrap()));
        let f = ffmpeg().unwrap();
        let niveau: Option<usize> = std::env::var("NIVEAU").ok().and_then(|n| n.parse().ok());
        for (_, (nom, fort, sans_moi)) in [("sans jeu", 0.0, false), ("jeu -12 dB", 0.25, false), ("jeu -6 dB", 0.5, true), ("jeu pareil", 1.0, true), ("jeu +6 dB", 2.0, true)].into_iter().enumerate().filter(|(i, _)| niveau.is_none_or(|n| n == *i)) {
            let (mut e, mut sur, mut faux) = (vec![], 0, 0);
            for _ in 0..8 {
                let p = conversation(90, 4, &mut g); let m = souvenirs(&p);
                let (a, l) = (20.0 + hasard(&mut g) * 35.0, 8.0 + hasard(&mut g) * 20.0);
                let (i0, n, j0) = ((a * 16000.0) as usize, (l * 16000.0) as usize, (hasard(&mut g) * 20.0 * 16000.0) as usize);
                let rv = (p.iter().flatten().map(|v| v * v).sum::<f32>() / p[0].len() as f32 * 1.6).sqrt(); let rj = (jeu.iter().map(|v| v * v).sum::<f32>() / jeu.len() as f32).sqrt();
                let x: Vec<f32> = (0..n).map(|i| p.iter().enumerate().filter(|(q, _)| !(sans_moi && *q == 0)).map(|(_, v)| v[i0 + i]).sum::<f32>() + jeu[(j0 + i) % jeu.len()] * fort * rv / rj).collect();
                let w = d.join("m.wav"); wav(&w, &x);
                let (t, s) = debut(&m.extrait(100.0, 190.0), &force(&f, &w, 1), 100.0 + a as f64 + (hasard(&mut g) as f64 - 0.5) * 3.0);
                sur += s as u32; if s { let k = (t - 100.0 - a as f64).abs() * 1000.0; if k > 150.0 { faux += 1 } else { e.push(k) } }
            }
            e.sort_by(f64::total_cmp);
            println!("{nom} : sûr {sur}/8, faux {faux}, écart médian {:.0} ms, pire {:.0} ms", e.get(e.len() / 2).unwrap_or(&-1.0), e.last().unwrap_or(&-1.0));
        }
    }
    fn film(perso: &str, tenue: &Tenue, hauteur: u32, d: &Path) -> Arc<Film> {
        let p = crate::perso::paquet(perso).unwrap_or(&crate::perso::paquets()[0]);
        let f = Film::new(Cle { perso: p.cle().into(), hauteur, cadrage: tenue.cadrage(None, Cadrage::Entier), contour: false, cadre: tenue.cadre().is_some(), skin: Default::default() }, p, d);
        for i in 0..f.plan().scenes.len() { f.prepare(i, &|| false).unwrap(); }
        Arc::new(f)
    }
    /// Un vrai clip fabriqué : jeu filmé, voix mélangées au son du jeu ; les persos doivent y être, au bon endroit, et bouger la bouche avec les voix.
    #[test]
    fn clip_de_bout_en_bout() {
        let Some(f) = ffmpeg() else { return };
        let (d, mut g) = (sortie("SORTIE"), 3u32);
        let p = conversation(30, 2, &mut g);
        let mut m = souvenirs(&p);
        let tenues = [Tenue { cadre: "neon".into(), ..Default::default() }, Tenue { effet: "flammes".into(), ..Default::default() }];
        // écran 1280 x 720, clip 960 x 540
        let ecran = [0, 0, 1280, 720];
        let mut eux: Vec<_> = (0..2).map(|q| {
            let fi = film(["evan", "erzo"][q], &tenues[q], 200, &d.join("cache"));
            let a = Arc::new(Allure { id: q as u64 + 1, corps: Corps::Film(fi.clone()), miroir: q == 1, tenue: tenues[q].clone(), gris: false, grave: None });
            let mut j = Joue::new(fi.plan(), q as u32 + 9); j.repos_seul = false;
            let ancre = Peintre::new(&a).repere(&a).0;
            (a, ancre, j, voix::Analyseur::default())
        }).collect();
        for k in 0..30 * 30 { for (q, (a, ancre, j, an)) in eux.iter_mut().enumerate() {
            an.pousse(&p[q][k * 16000 / 30..(k + 1) * 16000 / 30].iter().map(|v| *v as i16).collect::<Vec<_>>());
            let t = 100.0 + (k + 1) as f64 / 30.0;
            let pas = Pas { im: j.suite(t, an.etat(), an.forme()), tic: k as u64 + 1, voix: (an.etat(), an.ouverture()), dec: (0.0, 0.0) };
            m.vu(t, a.id, || Vue { a: a.clone(), texte: None, ech: 1.0, pas, coin: [[250, 980][q] - ancre[0], 720 - ancre[1]], alpha: 255 })
        } }
        let (a, l) = (9.37, 8.0);
        let son: Vec<f32> = (0..(l * 16000.0) as usize).map(|i| { let k = (a * 16000.0) as usize + i; p[0][k] + p[1][k] + (hasard(&mut g) - 0.5) * 900.0 }).collect();
        let (w, clip, neuf) = (d.join("son.wav"), d.join("clip.mp4"), d.join("clip-persos.mp4"));
        wav(&w, &son);
        let ok = Command::new(&f).args(["-v", "error", "-y", "-f", "lavfi", "-i", &format!("testsrc2=s=960x540:r=60:d={l}"), "-i"]).arg(&w).args(["-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-metadata", "title=Mon clip"]).arg(&clip).status().unwrap(); assert!(ok.success());
        // une étiquette inconnue de ffmpeg, comme celles des applis de clips
        let mut o = std::fs::read(&clip).unwrap(); o.extend([0, 0, 0, 28]); o.extend(b"uuid0123456789abcdefSALUT!!!"[..24].iter()); std::fs::write(&clip, &o).unwrap();
        let fiche = sonde(&f, &clip).unwrap();
        assert_eq!((fiche.l, fiche.h, fiche.sons), (960, 540, 1));
        let x = m.extrait(100.0, 130.0);
        let (t, sur) = debut(&x, &force(&f, &clip, 1), 108.0);
        assert!(sur && (t - 100.0 - a).abs() < 0.06, "calé à {} au lieu de {a} ({sur})", t - 100.0);
        let zone = |l, h| Zone::choisit(ecran, &[ecran], l, h);
        let r = monte(&f, &clip, &neuf, &x, zone, 108.0, &fiche, |_| {}).unwrap();
        assert!(matches!(r, Fin::Fait { cale: true, .. }), "{r:?}");
        let b = sonde(&f, &neuf).unwrap();
        assert!((b.l, b.h, b.sons) == (960, 540, 1) && (b.duree - fiche.duree).abs() < 0.1, "{b:?}");
        assert!(std::fs::read(&neuf).unwrap().windows(8).any(|w| w == b"SALUT!!!") || std::fs::read(&neuf).unwrap().windows(16).any(|w| w == b"0123456789abcdef"), "étiquette gardée");
        // déjà dedans : on ne les met pas deux fois
        assert_eq!(monte(&f, &neuf, &d.join("deux.mp4"), &x, zone, 108.0, &b, |_| {}), Ok(Fin::DejaVisibles));
        // personne à cet instant
        assert_eq!(monte(&f, &clip, &d.join("trois.mp4"), &Extrait { t0: 100.0, vues: vec![], sons: x.sons.clone() }, zone, 108.0, &fiche, |_| {}), Ok(Fin::Personne));
        if std::env::var_os("SORTIE").is_none() { let _ = std::fs::remove_dir_all(d); }
    }
}

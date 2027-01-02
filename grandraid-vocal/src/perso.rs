//! Les persos : lecture des dessins (dans l'exe, ou dans un dossier de PNG perso) et mise à la taille demandée.
//! Chaque expression est calculée UNE fois à la bonne taille ; ensuite l'appli ne fait plus que changer d'image.

use serde::Deserialize;
use std::{collections::HashMap, path::Path};

include!(concat!(env!("OUT_DIR"), "/fichiers.rs"));

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
#[repr(u8)]
pub enum Vue { Repos, Clin, Petite, PetiteC, Grande, GrandeC, Ronde, RondeC, Cri1, Cri2, Souffle1, Souffle2 }
pub const VUES: [(Vue, &str); 12] = [(Vue::Repos, ""), (Vue::Clin, "clin"), (Vue::Petite, "petite"), (Vue::PetiteC, "petite_c"), (Vue::Grande, "grande"), (Vue::GrandeC, "grande_c"), (Vue::Ronde, "rond"), (Vue::RondeC, "rond_c"), (Vue::Cri1, "cri1"), (Vue::Cri2, "cri2"), (Vue::Souffle1, "souffle1"), (Vue::Souffle2, "souffle2")];
const INCHANGE: [u8; 4] = [255, 0, 255, 0];

#[derive(Deserialize, Clone)]
pub struct Fiche { pub cle: String, pub nom: String, pub couleur: String, taille: [i32; 2], corps: [i32; 4], buste: [i32; 4], tete: [i32; 4], images: HashMap<String, Option<[i32; 2]>> }

/// Image RGBA (alpha non prémultiplié)
#[derive(Clone)]
pub struct Image { pub l: usize, pub h: usize, pub px: Vec<[u8; 4]> }

pub fn lit_png(o: &[u8]) -> Result<Image, String> {
    let mut d = png::Decoder::new(std::io::Cursor::new(o));
    d.set_transformations(png::Transformations::normalize_to_color8() | png::Transformations::ALPHA);
    let mut r = d.read_info().map_err(|e| e.to_string())?;
    let (l, h) = (r.info().width as usize, r.info().height as usize);
    if l == 0 || h == 0 || l * h > 40_000_000 { return Err("image vide ou trop grande".into()) }
    let mut t = vec![0; r.output_buffer_size().ok_or("image trop grande")?];
    let i = r.next_frame(&mut t).map_err(|e| e.to_string())?;
    let t = &t[..i.buffer_size()];
    let px = match i.color_type {
        png::ColorType::Rgba => t.chunks_exact(4).map(|c| [c[0], c[1], c[2], c[3]]).collect(),
        png::ColorType::GrayscaleAlpha => t.chunks_exact(2).map(|c| [c[0], c[0], c[0], c[1]]).collect(),
        png::ColorType::Rgb => t.chunks_exact(3).map(|c| [c[0], c[1], c[2], 255]).collect(),
        _ => t.iter().map(|&c| [c, c, c, 255]).collect(),
    };
    Ok(Image { l, h, px })
}

pub fn ecrit_png(i: &Image) -> Vec<u8> {
    let mut v = vec![];
    let mut e = png::Encoder::new(&mut v, i.l as u32, i.h as u32);
    e.set_color(png::ColorType::Rgba);
    e.set_depth(png::BitDepth::Eight);
    e.set_compression(png::Compression::Fast);
    let plat: Vec<u8> = i.px.iter().flatten().copied().collect();
    e.write_header().and_then(|mut w| w.write_image_data(&plat)).expect("png");
    v
}

fn fichier(n: &str) -> Option<&'static [u8]> { FICHIERS.iter().find(|f| f.0 == n).map(|f| f.1) }

/// Ordre d'affichage : les membres du Grand Raid d'abord.
pub const ORDRE: [&str; 10] = ["evan", "ink", "ashura", "luna", "erzo", "hanane", "sasaki", "darky", "chauvesouris", "rose"];

pub fn fiches() -> Vec<Fiche> { ORDRE.iter().filter_map(|c| serde_json::from_slice(fichier(&format!("{c}/fiche.json"))?).ok()).collect() }

/// Dossiers de PNG ajoutés par l'utilisateur : persos/<nom>/repos.png + parle.png (crie.png, souffle.png, clin.png en option)
pub fn persos_ajoutes(dossier: &Path) -> Vec<String> {
    let mut v: Vec<String> = std::fs::read_dir(dossier).into_iter().flatten().flatten().filter(|e| e.path().join("repos.png").is_file()).filter_map(|e| e.file_name().into_string().ok()).collect();
    v.sort();
    v
}

#[derive(Clone, Copy, PartialEq, Eq, Debug, Default, serde::Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Cadrage { #[default] Entier, Buste, Tete }

/// Les 12 expressions en grand.
pub struct Source { pub vues: Vec<Image>, rects: [[i32; 4]; 3], corps: [i32; 4] }

pub fn charge(cle: &str, ajoutes: &Path) -> Result<Source, String> {
    if let Some(n) = cle.strip_prefix("perso:") { return charge_dossier(&ajoutes.join(n)) }
    let f: Fiche = serde_json::from_slice(fichier(&format!("{cle}/fiche.json")).ok_or_else(|| format!("perso inconnu : {cle}"))?).map_err(|e| e.to_string())?;
    let base = lit_png(fichier(&format!("{cle}/base.png")).ok_or("dessin manquant")?)?;
    let mut vues = Vec::with_capacity(12);
    for (_, n) in VUES {
        let mut i = base.clone();
        if let Some(Some([x, y])) = f.images.get(n) {
            let p = lit_png(fichier(&format!("{cle}/{n}.png")).ok_or("dessin manquant")?)?;
            for j in 0..p.h { for k in 0..p.l { let c = p.px[j * p.l + k]; if c != INCHANGE { let o = (*y as usize + j) * i.l + *x as usize + k; i.px[o] = c } } }
        }
        vues.push(i);
    }
    Ok(Source { vues, rects: [[0, 0, f.taille[0], f.taille[1]], f.buste, f.tete], corps: f.corps })
}

fn charge_dossier(d: &Path) -> Result<Source, String> {
    let lis = |n: &str| std::fs::read(d.join(n)).ok().map(|o| lit_png(&o).map_err(|e| format!("{n} : {e}"))).transpose();
    let repos = lis("repos.png")?.ok_or_else(|| format!("il manque repos.png dans {}", d.display()))?;
    let parle = lis("parle.png")?.unwrap_or_else(|| repos.clone());
    let crie = lis("crie.png")?.unwrap_or_else(|| parle.clone());
    let souffle = lis("souffle.png")?.unwrap_or_else(|| parle.clone());
    let clin = lis("clin.png")?.unwrap_or_else(|| repos.clone());
    let (l, h) = (repos.l, repos.h);
    for (n, i) in [("parle", &parle), ("crie", &crie), ("souffle", &souffle), ("clin", &clin)] { if (i.l, i.h) != (l, h) { return Err(format!("{n}.png doit faire la même taille que repos.png ({l}×{h})")) } }
    let vues = VUES.iter().map(|(v, _)| match v { Vue::Repos => &repos, Vue::Clin => &clin, Vue::Cri1 | Vue::Cri2 => &crie, Vue::Souffle1 | Vue::Souffle2 => &souffle, _ => &parle }.clone()).collect();
    let (l, h) = (l as i32, h as i32);
    Ok(Source { vues, rects: [[0, 0, l, h], [0, 0, l, h * 6 / 10], [0, 0, l, h * 2 / 5]], corps: [0, 0, l, h] })
}

#[derive(Clone, PartialEq, Debug)]
pub struct Demande { pub cle: String, pub hauteur: u32, pub cadrage: Cadrage, pub miroir: bool, pub contour: bool, pub nom: Option<String> }

/// Une expression prête à afficher : BGRA prémultiplié, tel que Windows le veut.
pub struct Jeu { pub l: usize, pub h: usize, pub vues: Vec<Vec<u32>>, pub gris: Vec<u32> }

/// Filtre triangulaire : pour chaque pixel d'arrivée, (premier pixel source, poids)
fn poids(de: f32, n_src: usize, pas: f32, n: usize) -> Vec<(usize, Vec<f32>)> {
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

fn reduit(i: &Image, r: [i32; 4], l: usize, h: usize, miroir: bool, fondu: [f32; 3]) -> Vec<[f32; 4]> {
    let (wx, wy) = (poids(r[0] as f32, i.l, (r[2] - r[0]) as f32 / l as f32, l), poids(r[1] as f32, i.h, (r[3] - r[1]) as f32 / h as f32, h));
    let (y0, y1) = (wy[0].0, wy.last().map(|w| w.0 + w.1.len()).unwrap().min(i.h));
    let mut lignes = vec![[0f32; 4]; l * (y1 - y0)];
    for y in y0..y1 {
        let src = &i.px[y * i.l..(y + 1) * i.l];
        for (x, (a, w)) in wx.iter().enumerate() {
            let mut s = [0f32; 4];
            for (c, p) in src[*a..].iter().zip(w) { let q = c[3] as f32 * p; s[3] += q; for k in 0..3 { s[k] += c[k] as f32 * q / 255.0 } }
            lignes[(y - y0) * l + x] = s;
        }
    }
    let mut d = vec![[0f32; 4]; l * h];
    for (y, (a, w)) in wy.iter().enumerate() {
        for (j, p) in w.iter().enumerate() {
            if a + j >= y1 { break }
            let src = &lignes[(a + j - y0) * l..(a + j - y0 + 1) * l];
            for (o, s) in d[y * l..(y + 1) * l].iter_mut().zip(src) { for k in 0..4 { o[k] += s[k] * p } }
        }
        // bord coupé (buste, tête) : il s'efface en douceur
        let fy = ((h - y) as f32 - 0.5) / (fondu[2] * h as f32).max(0.01);
        for x in 0..l {
            let f = fy.min((x as f32 + 0.5) / (fondu[0] * h as f32).max(0.01)).min(((l - x) as f32 - 0.5) / (fondu[1] * h as f32).max(0.01));
            if f < 1.0 { let f = f * f * (3.0 - 2.0 * f); d[y * l + x].iter_mut().for_each(|v| *v *= f) }
        }
        if miroir { d[y * l..(y + 1) * l].reverse() }
    }
    d
}

fn range(d: &[[f32; 4]]) -> Vec<u32> {
    d.iter().map(|c| { let a = (c[3] + 0.5) as u32; let v = |x: f32| ((x + 0.5) as u32).min(a); a << 24 | v(c[0]) << 16 | v(c[1]) << 8 | v(c[2]) }).collect()
}

/// Contour blanc façon autocollant, calculé sur l'alpha.
fn contour(d: &mut [[f32; 4]], l: usize, h: usize, r: f32) {
    let a: Vec<f32> = d.iter().map(|c| c[3]).collect();
    let n = r.ceil() as isize;
    let mut disque = vec![];
    for y in -n..=n { for x in -n..=n { let f = (r + 0.5 - ((x * x + y * y) as f32).sqrt()).min(1.0); if f > 0.0 { disque.push((x, y, f)) } } }
    for y in 0..h as isize { for x in 0..l as isize {
        let o = y as usize * l + x as usize;
        if a[o] > 254.0 { continue }
        let mut m = 0f32;
        for &(i, j, f) in &disque { let (u, v) = (x + i, y + j); if u >= 0 && v >= 0 && u < l as isize && v < h as isize { m = m.max(a[v as usize * l + u as usize] * f); if m > 254.0 { break } } }
        let m = (m - a[o]).max(0.0);
        d[o].iter_mut().for_each(|c| *c += m);
    } }
}

/// Masque de texte (0..255), fourni par le système
pub struct Texte { pub l: usize, pub h: usize, pub a: Vec<u8> }

impl Source {
    pub fn prepare(&self, d: &Demande, texte: Option<&Texte>) -> Jeu {
        let r = self.rects[d.cadrage as usize];
        // « Entier » : la hauteur demandée est celle du corps, pas celle de l'image
        let plein = d.cadrage == Cadrage::Entier;
        let ech = if plein { d.hauteur as f32 / (self.corps[3] - self.corps[1]) as f32 } else { d.hauteur as f32 * 0.72 / (r[3] - r[1]) as f32 };
        let (l, h) = ((((r[2] - r[0]) as f32 * ech).round() as usize).max(8), (((r[3] - r[1]) as f32 * ech).round() as usize).max(8));
        let coupe = |x: bool| if !plein && x { 0.07 } else { 0.0 };
        let im = &self.vues[0];
        let touche = |x: i32| { let x = x.clamp(0, im.l as i32 - 1) as usize; (r[1]..r[3]).filter(|&y| im.px[y as usize * im.l + x][3] > 128).count() > 6 };
        let fondu = [coupe(r[0] > 0 && touche(r[0])), coupe(r[2] < im.l as i32 && touche(r[2])), if plein { 0.0 } else { 0.10 }];
        let marge = if d.contour { (h as f32 * 0.012).clamp(2.0, 7.0) } else { 0.0 };
        let m = marge.ceil() as usize + d.contour as usize;
        let bande = texte.map_or(0, |t| t.h + 2);
        let (tl, th) = ((l + 2 * m).max(texte.map_or(0, |t| t.l)), h + 2 * m + bande);
        let pose = |v: &Image| {
            let p = reduit(v, r, l, h, d.miroir, fondu);
            let mut g = vec![[0f32; 4]; tl * th];
            let ox = (tl - l) / 2;
            for y in 0..h { g[(y + m) * tl + ox..(y + m) * tl + ox + l].copy_from_slice(&p[y * l..(y + 1) * l]) }
            if d.contour { contour(&mut g[..tl * (h + 2 * m)], tl, h + 2 * m, marge) }
            if let Some(t) = texte {
                let (x0, y0) = ((tl - t.l) / 2, h + 2 * m);
                let lit = |x: isize, y: isize| if x >= 0 && y >= 0 && (x as usize) < t.l && (y as usize) < t.h { t.a[y as usize * t.l + x as usize] as f32 } else { 0.0 };
                for y in 0..t.h { for x in 0..t.l {
                    let mut o = 0f32;
                    for j in -2isize..=2 { for i in -2isize..=2 { if i * i + j * j <= 5 { o = o.max(lit(x as isize + i, y as isize + j)) } } }
                    let b = lit(x as isize, y as isize);
                    g[(y0 + y) * tl + x0 + x] = [b, b, b, o.max(b)];
                } }
            }
            range(&g)
        };
        let vues: Vec<Vec<u32>> = std::thread::scope(|s| {
            let moitie: Vec<_> = self.vues.chunks(4).map(|c| { let pose = &pose; s.spawn(move || c.iter().map(pose).collect::<Vec<_>>()) }).collect();
            moitie.into_iter().flat_map(|t| t.join().unwrap()).collect()
        });
        let gris = vues[0].iter().map(|&p| { let a = p >> 24; let g = (((p >> 16 & 255) * 77 + (p >> 8 & 255) * 150 + (p & 255) * 29) >> 8) * 3 / 4; a << 24 | g << 16 | g << 8 | g }).collect();
        Jeu { l: tl, h: th, vues, gris }
    }

    /// Petite image pour la page des réglages.
    pub fn vignette(&self, c: Cadrage, v: Vue, hauteur: u32) -> Vec<u8> {
        let j = self.prepare(&Demande { cle: String::new(), hauteur: if c == Cadrage::Entier { hauteur } else { (hauteur as f32 / 0.72) as u32 }, cadrage: c, miroir: false, contour: false, nom: None }, None);
        ecrit_png(&defait(&j.vues[v as usize], j.l, j.h))
    }
}

/// BGRA prémultiplié -> RGBA normal
pub fn defait(p: &[u32], l: usize, h: usize) -> Image {
    Image { l, h, px: p.iter().map(|&p| { let a = p >> 24; if a == 0 { return [0; 4] } let v = |x: u32| ((x & 255) * 255 / a).min(255) as u8; [v(p >> 16), v(p >> 8), v(p), a as u8] }).collect() }
}

/// « Le PNG de chaque expression » pour qui veut s'en servir ailleurs.
pub fn exporte(dossier: &Path) -> Result<usize, String> {
    let mut n = 0;
    for f in fiches() {
        let s = charge(&f.cle, dossier)?;
        let d = dossier.join(&f.nom);
        std::fs::create_dir_all(&d).map_err(|e| e.to_string())?;
        for (v, nom) in [(Vue::Repos, "repos"), (Vue::Clin, "clin"), (Vue::Grande, "parle"), (Vue::Petite, "parle_petit"), (Vue::Ronde, "parle_rond"), (Vue::Cri2, "crie"), (Vue::Souffle2, "souffle")] {
            std::fs::write(d.join(format!("{nom}.png")), ecrit_png(&s.vues[v as usize])).map_err(|e| e.to_string())?;
            n += 1;
        }
    }
    Ok(n)
}

//! Un perso = quelques morceaux d'image posés sur des filets de triangles, et la position de chaque nœud image par image.
//! L'appli fabrique les images une seule fois, à la taille voulue, puis ne fait plus que les afficher.

pub mod joue;

use serde::Deserialize;
use std::collections::BTreeMap;

#[derive(Deserialize, Clone, Debug)]
pub struct Texture { pub x: i32, pub y: i32, pub l: usize, pub h: usize, o: usize, n: usize }
#[derive(Deserialize, Clone, Debug)]
pub struct Couche { pub nom: String, sommets: usize, uv: [usize; 2], tri: [usize; 2] }
#[derive(Deserialize, Clone, Debug)]
pub struct Scene { pub images: usize, pub boucle: bool, pos: [usize; 2], /// pour chaque image et chaque couche : texture (-1 = rien, -2 = visage selon la voix)
    tex: Vec<Vec<i16>>, #[serde(default)] opa: Vec<Vec<u8>> }
#[derive(Deserialize, Clone, Debug)]
pub struct Fiche {
    pub cle: String, pub nom: String, pub couleur: String, pub ips: u32, /// boîte du corps au repos, cadrages
    pub corps: [f32; 4], pub buste: [f32; 4], pub tete: [f32; 4], textures: Vec<Texture>, couches: Vec<Couche>,
    /// visage : texture de base, puis retouches (yeux mi-clos, fermés ; bouches petite, grande, ronde)
    visage: usize, yeux: Vec<usize>, bouches: Vec<usize>, pub scenes: BTreeMap<String, Scene>, pub gestes: Vec<String>,
}

pub struct Perso { pub fiche: Fiche, tex: Vec<Image>, uv: Vec<Vec<[f32; 2]>>, tri: Vec<Vec<[u16; 3]>>, pos: BTreeMap<String, Vec<i16>> }

/// Image RGBA prémultipliée
#[derive(Clone)]
pub struct Image { pub x: f32, pub y: f32, pub l: usize, pub h: usize, pub px: Vec<[u8; 4]> }

fn lit_png(o: &[u8]) -> Result<(usize, usize, Vec<[u8; 4]>), String> {
    let mut r = png::Decoder::new(std::io::Cursor::new(o)).read_info().map_err(|e| e.to_string())?;
    let mut t = vec![0; r.output_buffer_size().ok_or("image trop grande")?];
    let i = r.next_frame(&mut t).map_err(|e| e.to_string())?;
    if i.color_type != png::ColorType::Rgba || i.bit_depth != png::BitDepth::Eight { return Err("il faut du RGBA".into()) }
    Ok((i.width as usize, i.height as usize, t[..i.buffer_size()].chunks_exact(4).map(|c| [c[0], c[1], c[2], c[3]]).collect()))
}
fn gonfle(o: &[u8]) -> Result<Vec<u8>, String> { use std::io::Read; let mut v = vec![]; flate2::read::ZlibDecoder::new(o).read_to_end(&mut v).map_err(|e| e.to_string())?; Ok(v) }
fn i16s(o: &[u8]) -> Vec<i16> { o.chunks_exact(2).map(|c| i16::from_le_bytes([c[0], c[1]])).collect() }
fn premul(c: [u8; 4]) -> [u8; 4] { let a = c[3] as u32; let f = |v: u8| ((v as u32 * a + 127) / 255) as u8; [f(c[0]), f(c[1]), f(c[2]), c[3]] }
/// dans une retouche, ce pixel veut dire « garde le visage de base »
const INCHANGE: [u8; 4] = [255, 0, 255, 0];
/// les positions sont en huitièmes de pixel
const PAS: f32 = 8.0;

impl Perso {
    pub fn lit(o: &[u8]) -> Result<Self, String> {
        if o.len() < 8 || &o[..4] != b"GRV1" { return Err("ce n'est pas un perso".into()) }
        let n = u32::from_le_bytes(o[4..8].try_into().unwrap()) as usize;
        let fiche: Fiche = serde_json::from_slice(o.get(8..8 + n).ok_or("fichier coupé")?).map_err(|e| e.to_string())?;
        let d = &o[8 + n..];
        let bout = |a: usize, n: usize| d.get(a..a + n).ok_or("fichier coupé".to_string());
        let mut brut = vec![];
        for t in &fiche.textures { let (l, h, px) = lit_png(bout(t.o, t.n)?)?; if (l, h) != (t.l, t.h) { return Err("taille d'image fausse".into()) } brut.push(px) }
        let base = fiche.visage;
        let retouche: Vec<usize> = fiche.yeux.iter().chain(&fiche.bouches).copied().collect();
        let tex = fiche.textures.iter().zip(&brut).enumerate().map(|(i, (t, px))| Image { x: t.x as f32, y: t.y as f32, l: t.l, h: t.h, px: px.iter().map(|&c| if i != base && retouche.contains(&i) && c == INCHANGE { c } else { premul(c) }).collect() }).collect();
        let mut uv = vec![]; let mut tri = vec![];
        for c in &fiche.couches {
            uv.push(i16s(&gonfle(bout(c.uv[0], c.uv[1])?)?).chunks_exact(2).map(|p| [p[0] as f32 / PAS, p[1] as f32 / PAS]).collect::<Vec<_>>());
            tri.push(i16s(&gonfle(bout(c.tri[0], c.tri[1])?)?).chunks_exact(3).map(|p| [p[0] as u16, p[1] as u16, p[2] as u16]).collect::<Vec<_>>());
            if uv.last().unwrap().len() != c.sommets || tri.last().unwrap().iter().flatten().any(|&i| i as usize >= c.sommets) { return Err("filet faux".into()) }
        }
        let total: usize = fiche.couches.iter().map(|c| c.sommets * 2).sum();
        let mut pos = BTreeMap::new();
        for (nom, s) in &fiche.scenes {
            let mut p = i16s(&gonfle(bout(s.pos[0], s.pos[1])?)?);
            if p.len() != total * s.images || s.tex.len() != s.images { return Err(format!("mouvement faux : {nom}")) }
            for i in total..p.len() { p[i] = p[i].wrapping_add(p[i - total]) } // rangé en différences
            pos.insert(nom.clone(), p);
        }
        Ok(Perso { fiche, tex, uv, tri, pos })
    }

    /// Le visage complet pour une paire (yeux, bouche) ; 0 = ouverts / fermée.
    fn visage(&self, y: usize, b: usize) -> Image {
        let mut v = self.tex[self.fiche.visage].clone();
        for (i, l) in [(y, &self.fiche.yeux), (b, &self.fiche.bouches)] {
            if i == 0 { continue }
            let Some(t) = l.get(i - 1).map(|&t| &self.tex[t]) else { continue };
            let (ox, oy) = ((t.x - v.x) as usize, (t.y - v.y) as usize);
            for j in 0..t.h { for k in 0..t.l { let c = t.px[j * t.l + k]; if c != INCHANGE { v.px[(oy + j) * v.l + ox + k] = c } } }
        }
        v
    }

    /// Prépare les morceaux à l'échelle voulue (fabriquer les images demande ensuite très peu de calcul).
    pub fn atelier(&self, ech: f32, miroir: bool) -> Atelier<'_> {
        let gros = ech * 2.0;
        let utile: Vec<bool> = (0..self.tex.len()).map(|i| i != self.fiche.visage && !self.fiche.yeux.contains(&i) && !self.fiche.bouches.contains(&i)).collect();
        let (ny, nb) = (self.fiche.yeux.len() + 1, self.fiche.bouches.len() + 1);
        let tex = self.tex.iter().zip(&utile).map(|(t, &u)| if u { reduit(t, gros) } else { Image { x: 0.0, y: 0.0, l: 0, h: 0, px: vec![] } }).collect();
        let visages = (0..ny * nb).map(|i| if i % nb == 0 || i / nb == 0 { Some(reduit(&self.visage(i / nb, i % nb), gros)) } else { None }).collect();
        Atelier { p: self, ech, miroir, tex, visages, nb }
    }

    /// Boîte (px du dessin) qui contient tous les nœuds visibles d'une image.
    pub fn boite(&self, scene: &str, i: usize) -> [f32; 4] {
        let (s, p) = (&self.fiche.scenes[scene], &self.pos[scene]);
        let total: usize = self.fiche.couches.iter().map(|c| c.sommets * 2).sum();
        let mut b = [f32::MAX, f32::MAX, f32::MIN, f32::MIN]; let mut o = total * i;
        for (k, c) in self.fiche.couches.iter().enumerate() {
            if s.tex[i][k] != -1 { for q in p[o..o + c.sommets * 2].chunks_exact(2) { let (x, y) = (q[0] as f32 / PAS, q[1] as f32 / PAS); b = [b[0].min(x), b[1].min(y), b[2].max(x), b[3].max(y)] } }
            o += c.sommets * 2;
        }
        b
    }
}

/// Moyenne exacte de la zone couverte par chaque pixel d'arrivée (agrandit en lissant si besoin).
fn reduit(i: &Image, e: f32) -> Image {
    if e >= 1.0 { return Image { x: i.x, y: i.y, l: i.l, h: i.h, px: i.px.clone() } }
    let (l, h) = ((i.l as f32 * e).ceil() as usize + 1, (i.h as f32 * e).ceil() as usize + 1);
    let poids = |n: usize, m: usize| -> Vec<(usize, Vec<f32>)> { (0..n).map(|k| { let (a, b) = (k as f32 / e, (k as f32 + 1.0) / e); let j0 = (a as usize).min(m); let j1 = (b.ceil() as usize).min(m); (j0, (j0..j1).map(|j| ((b.min(j as f32 + 1.0) - a.max(j as f32)).max(0.0)) * e).collect()) }).collect() };
    let (wx, wy) = (poids(l, i.l), poids(h, i.h));
    let mut t = vec![[0f32; 4]; l * i.h];
    for y in 0..i.h { for (x, (a, w)) in wx.iter().enumerate() { let o = &mut t[y * l + x]; for (c, p) in i.px[y * i.l + a.min(&(i.l - 1))..].iter().zip(w) { for k in 0..4 { o[k] += c[k] as f32 * p } } } }
    let mut px = vec![[0u8; 4]; l * h];
    for (y, (a, w)) in wy.iter().enumerate() { for x in 0..l { let mut s = [0.5f32; 4]; for (j, p) in w.iter().enumerate() { for k in 0..4 { s[k] += t[(a + j) * l + x][k] * p } } px[y * l + x] = [s[0] as u8, s[1] as u8, s[2] as u8, s[3] as u8] } }
    Image { x: i.x, y: i.y, l, h, px }
}

pub struct Atelier<'a> { p: &'a Perso, ech: f32, miroir: bool, tex: Vec<Image>, visages: Vec<Option<Image>>, nb: usize }

impl Atelier<'_> {
    /// Fabrique une image. `cadre` (px du dessin) -> tableau BGRA prémultiplié de taille (l, h).
    pub fn image(&self, scene: &str, i: usize, yeux: usize, bouche: usize, cadre: [f32; 2], l: usize, h: usize) -> Vec<u32> {
        let (gl, gh, g) = (l * 2, h * 2, self.ech * 2.0);
        let mut c = vec![[0u8; 4]; gl * gh];
        let (s, p) = (&self.p.fiche.scenes[scene], &self.p.pos[scene]);
        let total: usize = self.p.fiche.couches.iter().map(|c| c.sommets * 2).sum();
        let mut o = total * i;
        let mut som: Vec<[f32; 2]> = vec![];
        for (k, co) in self.p.fiche.couches.iter().enumerate() {
            let q = &p[o..o + co.sommets * 2]; o += co.sommets * 2;
            let t = match s.tex[i][k] { -1 => continue, -2 => { let v = yeux * self.nb + bouche; match &self.visages[v] { Some(t) => t, None => self.visages[bouche].as_ref().unwrap() } } n => &self.tex[n as usize] };
            let e = if t.l == 0 { continue } else if g >= 1.0 { 1.0 } else { g };
            som.clear();
            som.extend(q.chunks_exact(2).map(|v| { let x = (v[0] as f32 / PAS - cadre[0]) * g; [if self.miroir { gl as f32 - x } else { x }, (v[1] as f32 / PAS - cadre[1]) * g] }));
            let opa = s.opa.get(i).and_then(|v| v.get(k)).copied().unwrap_or(255);
            for &[a, b, d] in &self.p.tri[k] {
                let uv = |n: u16| { let v = self.p.uv[k][n as usize]; [(v[0] - t.x) * e, (v[1] - t.y) * e] };
                triangle(&mut c, gl, gh, [som[a as usize], som[b as usize], som[d as usize]], [uv(a), uv(b), uv(d)], t, opa as u32);
            }
        }
        // deux fois plus grand puis moyenne : bords bien lisses
        let mut r = vec![0u32; l * h];
        for y in 0..h { for x in 0..l {
            let (a, b) = (y * 2 * gl + x * 2, (y * 2 + 1) * gl + x * 2);
            let m = |k: usize| (c[a][k] as u32 + c[a + 1][k] as u32 + c[b][k] as u32 + c[b + 1][k] as u32 + 2) >> 2;
            r[y * l + x] = m(3) << 24 | m(0) << 16 | m(1) << 8 | m(2);
        } }
        r
    }
}

/// Un triangle d'image, sans trou ni double passage entre voisins (les deux calculent le bord commun pareil).
fn triangle(c: &mut [[u8; 4]], l: usize, h: usize, p: [[f32; 2]; 3], uv: [[f32; 2]; 3], t: &Image, opa: u32) {
    let (x1, y1, x2, y2) = (p[1][0] - p[0][0], p[1][1] - p[0][1], p[2][0] - p[0][0], p[2][1] - p[0][1]);
    let det = x1 * y2 - x2 * y1;
    if det.abs() < 1e-4 { return }
    let (u1, v1, u2, v2) = (uv[1][0] - uv[0][0], uv[1][1] - uv[0][1], uv[2][0] - uv[0][0], uv[2][1] - uv[0][1]);
    let (ux, uy, vx, vy) = ((u1 * y2 - u2 * y1) / det, (u2 * x1 - u1 * x2) / det, (v1 * y2 - v2 * y1) / det, (v2 * x1 - v1 * x2) / det);
    let (haut, bas) = (p[0][1].min(p[1][1]).min(p[2][1]), p[0][1].max(p[1][1]).max(p[2][1]));
    let (ya, yb) = (((haut - 0.5).ceil().max(0.0)) as usize, ((bas - 0.5).ceil().clamp(0.0, h as f32)) as usize);
    for y in ya..yb {
        let yc = y as f32 + 0.5;
        let (mut g, mut d) = (f32::MAX, f32::MIN);
        for (a, b) in [(0, 1), (1, 2), (2, 0)] {
            let (a, b) = if p[a][1] < p[b][1] || (p[a][1] == p[b][1] && p[a][0] < p[b][0]) { (p[a], p[b]) } else { (p[b], p[a]) };
            if yc >= a[1] && yc < b[1] { let x = a[0] + (b[0] - a[0]) * ((yc - a[1]) / (b[1] - a[1])); g = g.min(x); d = d.max(x) }
        }
        if g >= d { continue }
        let (xa, xb) = (((g - 0.5).ceil().max(0.0)) as usize, ((d - 0.5).ceil().clamp(0.0, l as f32)) as usize);
        if xa >= xb { continue }
        let (dx, dy) = (xa as f32 + 0.5 - p[0][0], yc - p[0][1]);
        let (mut u, mut v) = (uv[0][0] + ux * dx + uy * dy - 0.5, uv[0][1] + vx * dx + vy * dy - 0.5);
        for o in &mut c[y * l + xa..y * l + xb] {
            let (fu, fv) = (u.floor(), v.floor());
            let (iu, iv) = (fu as isize, fv as isize);
            if iu >= 0 && iv >= 0 && (iu as usize) + 1 < t.l && (iv as usize) + 1 < t.h {
                let k = iv as usize * t.l + iu as usize;
                let (a, b, e, f) = (t.px[k], t.px[k + 1], t.px[k + t.l], t.px[k + t.l + 1]);
                if a[3] | b[3] | e[3] | f[3] != 0 {
                    let (wu, wv) = (((u - fu) * 256.0) as u32, ((v - fv) * 256.0) as u32);
                    let (w0, w1, w2, w3) = ((256 - wu) * (256 - wv), wu * (256 - wv), (256 - wu) * wv, wu * wv);
                    let m = |i: usize| (a[i] as u32 * w0 + b[i] as u32 * w1 + e[i] as u32 * w2 + f[i] as u32 * w3 + 32768) >> 16;
                    let (mut s, mut al) = ([m(0), m(1), m(2)], m(3));
                    if opa < 255 { s.iter_mut().for_each(|v| *v = *v * opa / 255); al = al * opa / 255 }
                    let r = 255 - al;
                    for i in 0..3 { o[i] = (s[i] + (o[i] as u32 * r + 127) / 255).min(255) as u8 }
                    o[3] = (al + (o[3] as u32 * r + 127) / 255).min(255) as u8;
                }
            }
            u += ux; v += vx;
        }
    }
}

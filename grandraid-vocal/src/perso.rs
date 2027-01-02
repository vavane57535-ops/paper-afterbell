//! Les persos disponibles : ceux du Grand Raid (animés, dans l'exe) et les images PNG ajoutées par l'utilisateur.

use crate::film::Paquet;
use serde::{Deserialize, Serialize};
use std::{path::Path, sync::OnceLock};

include!(concat!(env!("OUT_DIR"), "/fichiers.rs"));

/// Ordre d'affichage : les membres du Grand Raid. Ceux qui ne sont pas encore dans l'exe sont simplement sautés.
const ORDRE: [&str; 8] = ["evan", "ink", "ashura", "luna", "erzo", "hanane", "sasaki", "darky"];
pub fn paquets() -> &'static [Paquet] {
    static P: OnceLock<Vec<Paquet>> = OnceLock::new();
    P.get_or_init(|| { let mut v: Vec<Paquet> = PAQUETS.iter().filter_map(|o| Paquet::lit(o).ok()).collect(); v.sort_by_key(|p| ORDRE.iter().position(|o| *o == p.cle()).unwrap_or(99)); v })
}
pub fn paquet(cle: &str) -> Option<&'static Paquet> { paquets().iter().find(|p| p.cle() == cle) }

#[derive(Clone, Copy, PartialEq, Eq, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Cadrage { #[default] Entier, Buste, Tete }

/// Ce qui demande de recalculer les images
#[derive(Clone, PartialEq, Eq, Debug)]
pub struct Cle {
    pub perso: String, pub hauteur: u32, pub cadrage: Cadrage, pub contour: bool,
    /// dans un cadre : rien ne s'efface aux bords, et on garde toute la largeur (c'est le cadre qui coupe)
    pub cadre: bool, pub skin: crate::skin::Skin,
}

/// Image RGBA (transparence non multipliée)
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

/// Dossiers de PNG ajoutés par l'utilisateur : persos/<nom>/repos.png + parle.png (crie.png, clin.png en option)
pub fn ajoutes(dossier: &Path) -> Vec<String> {
    let mut v: Vec<String> = std::fs::read_dir(dossier).into_iter().flatten().flatten().filter(|e| e.path().join("repos.png").is_file()).filter_map(|e| e.file_name().into_string().ok()).collect();
    v.sort();
    v
}
/// Tous les persos, dans l'ordre de la liste : (clé, nom, couleur)
pub fn tous(dossier: &Path) -> Vec<(String, String, String)> {
    paquets().iter().map(|p| (p.cle().into(), p.nom().into(), p.couleur().into())).chain(ajoutes(dossier).into_iter().map(|n| (format!("perso:{n}"), n, "#c8ccd8".into()))).collect()
}
/// Petite image (PNG) pour la page des réglages.
pub fn vignette(cle: &str, vue: &str, dossier: &Path) -> Option<Vec<u8>> {
    match cle.strip_prefix("perso:") {
        Some(n) => { let d = dossier.join(n); std::fs::read(d.join(match vue { "cri" => "crie.png", "repos" => "repos.png", _ => "parle.png" })).or_else(|_| std::fs::read(d.join("parle.png"))).or_else(|_| std::fs::read(d.join("repos.png"))).ok() }
        None => { let v = |v: &str| VIGNETTES.iter().find(|x| x.0 == format!("{cle}/{v}")).map(|x| x.1.to_vec()); v(vue).or_else(|| v("repos")) }
    }
}

/// Les expressions d'un perso en PNG, prêtes à la bonne taille : couleur multipliée par la transparence, comme Windows le veut.
pub struct Jeu { pub l: usize, pub h: usize, pub vues: [Vec<u32>; 4] }
impl Jeu { pub fn gabarit(&self, hauteur: u32) -> crate::habit::Gabarit { crate::habit::Gabarit { l: self.l, h: self.h, ancre: [self.l as i32 / 2, self.h as i32], corps: [self.l as i32, self.h as i32], hauteur } } }
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
#[repr(u8)]
pub enum Vue { Repos, Clin, Parle, Crie }

fn reduit(i: &Image, l: usize, h: usize, bas: usize) -> Vec<u32> {
    // moyenne des points couverts (réduction) ou point le plus proche (agrandissement) : suffisant pour des images posées telles quelles
    let haut = bas as f32 / h as f32;
    let (px, py) = (i.l as f32 / l as f32, i.h as f32 * haut / h as f32);
    let mut o = Vec::with_capacity(l * h);
    for y in 0..h { for x in 0..l {
        let b = |c: usize, p: f32, n: usize| { let a = (c as f32 * p) as usize; (a.min(n - 1), (((c + 1) as f32 * p).ceil() as usize).clamp(a + 1, n.max(a + 1)).min(n)) };
        let ((x0, x1), (y0, y1)) = (b(x, px, i.l), b(y, py, i.h));
        let (mut s, mut n) = ([0u32; 4], 0);
        for v in y0..y1 { for c in &i.px[v * i.l + x0..v * i.l + x1] { let a = c[3] as u32; s[3] += a; for k in 0..3 { s[k] += c[k] as u32 * a / 255 } n += 1 } }
        let m = s.map(|v| v / n.max(1));
        o.push(m[3] << 24 | m[0] << 16 | m[1] << 8 | m[2]);
    } }
    o
}
pub fn charge_png(d: &Path, c: &Cle) -> Result<Jeu, String> {
    let lis = |n: &str| std::fs::read(d.join(n)).ok().map(|o| lit_png(&o).map_err(|e| format!("{n} : {e}"))).transpose();
    let repos = lis("repos.png")?.ok_or_else(|| format!("il manque repos.png dans {}", d.display()))?;
    let parle = lis("parle.png")?.unwrap_or_else(|| repos.clone());
    let crie = lis("crie.png")?.unwrap_or_else(|| parle.clone());
    let clin = lis("clin.png")?.unwrap_or_else(|| repos.clone());
    for (n, i) in [("parle", &parle), ("crie", &crie), ("clin", &clin)] { if (i.l, i.h) != (repos.l, repos.h) { return Err(format!("{n}.png doit faire la même taille que repos.png ({}×{})", repos.l, repos.h)) } }
    // buste, tête : on garde le haut de l'image
    let part = match c.cadrage { Cadrage::Entier => 1.0, Cadrage::Buste => 0.6, Cadrage::Tete => 0.4 };
    let h = (c.hauteur as f32 * if c.cadrage == Cadrage::Entier { 1.0 } else { 0.72 }).max(8.0) as usize;
    let l = ((repos.l as f32 / (repos.h as f32 * part) * h as f32) as usize).clamp(8, 4000);
    Ok(Jeu { l, h, vues: [&repos, &clin, &parle, &crie].map(|i| reduit(i, l, h, (h as f32 * part) as usize)) })
}

#[cfg(test)]
mod essais {
    use super::*;
    #[test]
    fn images_ajoutees() {
        let d = std::env::temp_dir().join(format!("grv-png-{}", std::process::id()));
        std::fs::create_dir_all(d.join("Toto")).unwrap();
        let ecrit = |n: &str, c: [u8; 4], h: u32| { let mut v = vec![]; let mut e = png::Encoder::new(&mut v, 40, h); e.set_color(png::ColorType::Rgba); e.set_depth(png::BitDepth::Eight); e.write_header().unwrap().write_image_data(&c.repeat(40 * h as usize)).unwrap(); std::fs::write(d.join("Toto").join(n), v).unwrap() };
        ecrit("repos.png", [200, 100, 50, 128], 80);
        ecrit("parle.png", [0, 255, 0, 255], 80);
        assert_eq!(ajoutes(&d), ["Toto"]);
        let c = Cle { perso: "perso:Toto".into(), hauteur: 60, cadrage: Cadrage::Entier, contour: false, cadre: false, skin: Default::default() };
        let j = charge_png(&d.join("Toto"), &c).unwrap();
        assert_eq!((j.l, j.h), (30, 60));
        assert_eq!(j.vues[Vue::Repos as usize][900], 128 << 24 | 100 << 16 | 50 << 8 | 25);
        assert_eq!(j.vues[Vue::Crie as usize][900], 0xFF00FF00, "sans crie.png : parle.png");
        ecrit("clin.png", [1, 1, 1, 255], 70);
        assert!(charge_png(&d.join("Toto"), &c).is_err());
        let _ = std::fs::remove_dir_all(d);
    }
    #[test]
    fn tout_ce_qui_est_dans_l_exe_se_lit() {
        assert_eq!(paquets().len(), PAQUETS.len());
        for p in paquets() { for v in ["repos", "petite", "grande", "clin"] { assert!(lit_png(&vignette(p.cle(), v, Path::new("")).unwrap()).is_ok()) } assert!(p.plan().scenes.contains_key("repos")) }
    }
}

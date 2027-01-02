//! Ce que coûte un perso pendant le jeu : `cout DOSSIER LISTE FICHE SON.wav HAUTEUR`
//! Images calculées d'avance, réduites à la taille affichée, rangées compressées en mémoire ; à chaque image :
//! écouter la voix, choisir l'image, la décompresser. (L'affichage par Windows n'est pas compté ici.)
use std::{collections::HashMap, time::{Duration, Instant}};

fn lit(f: &str, h2: usize) -> Option<(usize, usize, Vec<u8>)> {
    let mut d = png::Decoder::new(std::io::BufReader::new(std::fs::File::open(f).ok()?)); d.set_transformations(png::Transformations::STRIP_16 | png::Transformations::EXPAND);
    let mut r = d.read_info().ok()?; let mut b = vec![0; r.output_buffer_size()?]; let i = r.next_frame(&mut b).ok()?;
    let (l, h) = (i.width as usize, i.height as usize); let l2 = l * h2 / h; let mut o = vec![0u8; l2 * h2 * 4];
    for y in 0..h2 { for x in 0..l2 {
        let (x0, x1, y0, y1) = (x * l / l2, ((x + 1) * l / l2).max(x * l / l2 + 1), y * h / h2, ((y + 1) * h / h2).max(y * h / h2 + 1)); let mut s = [0u32; 4];
        for v in y0..y1 { for u in x0..x1 { let p = &b[(v * l + u) * 4..][..4]; let a = p[3] as u32; for k in 0..3 { s[2 - k] += p[k] as u32 * a / 255 } s[3] += a } }
        let n = ((x1 - x0) * (y1 - y0)) as u32; for k in 0..4 { o[(y * l2 + x) * 4 + k] = (s[k] / n) as u8 }
    } }
    Some((l2, h2, o))
}
fn main() {
    let a: Vec<String> = std::env::args().collect(); let h: usize = a[5].parse().unwrap();
    let noms: Vec<String> = std::fs::read_to_string(&a[2]).unwrap().lines().map(|l| l.trim().replace(' ', "_")).collect();
    let (mut pack, mut octets, mut taille) = (HashMap::new(), 0, 0);
    for n in &noms { if let Some((_, _, o)) = lit(&format!("{}/{n}.png", a[1]), h) { taille = o.len(); let c = lz4_flex::compress(&o); octets += c.len(); pack.insert(n.clone(), c); } }
    let b = std::fs::read(&a[4]).unwrap(); let d = b.windows(4).position(|w| w == b"data").unwrap() + 8; let x: Vec<i16> = b[d..].chunks_exact(2).map(|c| i16::from_le_bytes([c[0], c[1]])).collect();
    let plan: marionnette::joue::Plan = serde_json::from_slice(&std::fs::read(&a[3]).unwrap()).unwrap(); let ips = plan.ips as usize;
    let mut ecran = vec![0u8; taille]; let (mut te, mut tc, mut td, mut pire, mut n, mut manque) = (Duration::ZERO, Duration::ZERO, Duration::ZERO, Duration::ZERO, 0usize, 0usize);
    for _ in 0..20 {
        let (mut v, mut j) = (voix::Analyseur::default(), marionnette::joue::Joue::selon(plan.clone(), 63)); let (mut fait, mut k) = (0, 0);
        while (k + 1) * 16000 / ips <= x.len() {
            let t0 = Instant::now(); let but = (k + 1) * 16000 / ips; while fait + 320 <= but { v.pousse(&x[fait..fait + 320]); fait += 320 }
            let t1 = Instant::now(); let i = j.suite(k as f64 / ips as f64, v.etat(), v.forme()); let t2 = Instant::now();
            let nom = format!("{}_{}_{}_{}", j.nom(i.scene), i.i, i.yeux, i.bouche);
            match pack.get(&nom) { Some(c) => { lz4_flex::decompress_into(c, &mut ecran).unwrap(); std::hint::black_box(&ecran); } None => manque += 1 }
            let t3 = Instant::now(); te += t1 - t0; tc += t2 - t1; td += t3 - t2; pire = pire.max(t3 - t0); k += 1; n += 1;
        }
    }
    let p = |d: Duration| d.as_secs_f64() * ips as f64 / n as f64 * 100.0;
    println!("{} images de {h} px de haut, {manque} manquantes : {:.1} Mo en mémoire ({:.0} % de la taille brute)", pack.len(), octets as f64 / 1e6, octets as f64 * 100.0 / (taille * pack.len()) as f64);
    println!("un perso : écoute {:.3} % + choix {:.3} % + image {:.3} % = {:.3} % d'un cœur ; image la plus longue {:.2} ms", p(te), p(tc), p(td), p(te + tc + td), pire.as_secs_f64() * 1e3);
}

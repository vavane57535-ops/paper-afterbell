//! Délai entre le début d'un mot et l'ouverture de la bouche, et part du temps où la bouche s'ouvre pour rien : `delai fichiers…`
//! Les fichiers dont le nom commence par voix__ ou mix__ servent au délai, les autres (bruit__, souffle__, respire__, toux__) aux fausses alertes.
use voix::*;
fn lit(p: &str) -> Vec<i16> {
    let b = std::fs::read(p).unwrap(); let mut i = 12;
    while i + 8 < b.len() { let n = u32::from_le_bytes(b[i + 4..i + 8].try_into().unwrap()) as usize; if &b[i..i + 4] == b"data" { let f = (i + 8 + n).min(b.len()); return b[i + 8..f].chunks_exact(2).map(|c| i16::from_le_bytes([c[0], c[1]])).collect() } i += 8 + n + (n & 1) }
    vec![]
}
fn main() {
    let (mut tous, mut rates) = (vec![], 0);
    for p in std::env::args().skip(1) {
        let nom = p.rsplit('/').next().unwrap().trim_end_matches(".wav").to_string();
        let x = lit(&p); let mut an = Analyseur::default(); an.silence(500);
        // 10 ms par pas
        let db: Vec<f32> = x.chunks(160).map(|c| 10.0 * (c.iter().map(|v| (*v as f32 / 32768.0).powi(2)).sum::<f32>() / c.len() as f32).max(1e-12).log10()).collect();
        let (mut ouv, mut alertes, mut o) = (vec![], 0, false);
        for c in x.chunks(160) { an.pousse(c); let q = an.etat() != Etat::Silence && an.forme() != Forme::Fermee; if q && !o { alertes += 1 } o = q; ouv.push(q) }
        let s = ouv.iter().filter(|q| **q).count() as f32 / ouv.len() as f32 * 100.0;
        if nom.starts_with("voix") || nom.starts_with("mix") || nom.starts_with("cri") {
            let mut t = db.clone(); t.sort_by(f32::total_cmp); let (bas, haut) = (t[t.len() / 20].max(-80.0), t[t.len() * 95 / 100]);
            let seuil = (haut - 22.0).max(bas + 8.0);
            let mut d = vec![];
            for i in 30..db.len().saturating_sub(40) { if db[i] > seuil && db[i + 1] > seuil && db[i + 3] > seuil && db[i - 25..i].iter().all(|v| *v < seuil) && !ouv[i - 1] { match ouv[i..i + 40].iter().position(|q| *q) { Some(k) => d.push(k as f32 * 10.0), None => rates += 1 } } }
            d.sort_by(f32::total_cmp); println!("{nom:<28} bouche ouverte {s:>4.0} %  débuts {:>3}  délai médian {:>4.0} ms", d.len(), d.get(d.len() / 2).copied().unwrap_or(-1.0)); tous.extend(d);
        } else { println!("{nom:<28} bouche ouverte {s:>4.0} %  ouvertures {alertes:>3} en {:.0} s", x.len() as f32 / 16000.0) }
    }
    tous.sort_by(f32::total_cmp); if !tous.is_empty() { println!("TOUT : {} débuts, médian {:.0} ms, 9 sur 10 sous {:.0} ms, ratés {rates}", tous.len(), tous[tous.len() / 2], tous[tous.len() * 9 / 10]) }
}

//! Aperçu : un enregistrement -> le vrai détecteur -> le vrai moteur de l'appli -> images brutes (BGRA) sur la sortie.
//! apercu PERSO.grv SON16k.wav liste    |    apercu PERSO.grv SON16k.wav LARGEUR HAUTEUR ECHELLE X0 Y0    |    apercu PERSO.grv scene ech x0 y0 l h scene:i:yeux:bouche…
use std::io::Write;
fn main() {
    let a: Vec<String> = std::env::args().collect();
    if a[3] == "liste3d" { return liste(&a[1], &a[2]) }
    let p = marionnette::Perso::lit(&std::fs::read(&a[1]).unwrap()).unwrap();
    let a = &a; let n = |i: usize| a[i].parse::<f32>().unwrap();
    let mut s = std::io::stdout().lock();
    let sort = |v: Vec<u32>, s: &mut std::io::StdoutLock| s.write_all(&v.iter().flat_map(|c| c.to_le_bytes()).collect::<Vec<u8>>()).unwrap();
    if a[2] == "scene" {
        let t = p.atelier(n(3), false);
        for q in &a[8..] { let q: Vec<&str> = q.split(':').collect(); sort(t.image(q[0], q[1].parse().unwrap(), q[2].parse().unwrap(), q[3].parse().unwrap(), [n(4), n(5)], n(6) as usize, n(7) as usize), &mut s) }
        return;
    }
    let x = son(&a[2]);
    let (mut v, mut j) = (voix::Analyseur::default(), marionnette::joue::Joue::new(&p, 7));
    let mut fait = 0usize;
    let mut file = vec![];
    while fait < x.len() {
        let but = ((file.len() + 1) * 16000 / p.fiche.ips as usize).min(x.len());
        while fait + 320 <= but { v.pousse(&x[fait..fait + 320]); fait += 320 }
        if but == x.len() { fait = but }
        file.push(j.suite(file.len() as f64 / p.fiche.ips as f64, v.etat(), v.forme()));
    }
    if a[3] == "liste" { for i in &file { println!("{} {} {} {}", j.nom(i.scene), i.i, i.yeux, i.bouche) } return }
    let t = p.atelier(n(5), false);
    // quatre fils : chaque image est indépendante
    for bloc in file.chunks(48) {
        let r: Vec<Vec<u32>> = std::thread::scope(|f| {
            let t = &t; let j = &j;
            let fils: Vec<_> = bloc.chunks(12).map(|c| f.spawn(move || c.iter().map(|i| t.image(j.nom(i.scene), i.i as usize, i.yeux as usize, i.bouche as usize, [n(6), n(7)], n(3) as usize, n(4) as usize)).collect::<Vec<_>>())).collect();
            fils.into_iter().flat_map(|f| f.join().unwrap()).collect()
        });
        for i in r { sort(i, &mut s) }
    }
}
fn son(f: &str) -> Vec<i16> {
    let b = std::fs::read(f).unwrap(); let d = b.windows(4).position(|w| w == b"data").unwrap() + 8;
    b[d..].chunks_exact(2).map(|c| i16::from_le_bytes([c[0], c[1]])).collect()
}
/// apercu FICHE.json SON16k.wav liste3d : « scene image yeux bouche [ancienne_scene image part] » pour chaque image
fn liste(fiche: &str, f: &str) {
    let x = son(f); let plan: marionnette::joue::Plan = serde_json::from_slice(&std::fs::read(fiche).unwrap()).unwrap(); let ips = plan.ips as usize;
    let (mut v, mut j) = (voix::Analyseur::default(), marionnette::joue::Joue::selon(plan, std::env::args().nth(4).map_or(7, |g| g.parse().unwrap()))); let (mut fait, mut n) = (0, 0);
    while (n + 1) * 16000 / ips <= x.len() {
        let but = (n + 1) * 16000 / ips; while fait + 320 <= but { v.pousse(&x[fait..fait + 320]); fait += 320 }
        let i = j.suite(n as f64 / ips as f64, v.etat(), v.forme()); let a = i.avant.map(|(s, i, k)| format!(" {} {i} {k}", j.nom(s))).unwrap_or_default();
        println!("{} {} {} {}{a}", j.nom(i.scene), i.i, i.yeux, i.bouche); n += 1;
    }
}

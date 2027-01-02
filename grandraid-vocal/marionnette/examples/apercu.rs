//! Aperçu : un enregistrement -> le vrai détecteur -> le vrai moteur de l'appli -> images brutes (BGRA) sur la sortie.
//! apercu PERSO.grv SON16k.wav LARGEUR HAUTEUR ECHELLE X0 Y0    |    apercu PERSO.grv scene ech x0 y0 l h scene:i:yeux:bouche…
use std::io::Write;
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let p = marionnette::Perso::lit(&std::fs::read(&a[1]).unwrap()).unwrap();
    let n = |i: usize| a[i].parse::<f32>().unwrap();
    let mut s = std::io::stdout().lock();
    let sort = |v: Vec<u32>, s: &mut std::io::StdoutLock| s.write_all(&v.iter().flat_map(|c| c.to_le_bytes()).collect::<Vec<u8>>()).unwrap();
    if a[2] == "scene" {
        let t = p.atelier(n(3), false);
        for q in &a[8..] { let q: Vec<&str> = q.split(':').collect(); sort(t.image(q[0], q[1].parse().unwrap(), q[2].parse().unwrap(), q[3].parse().unwrap(), [n(4), n(5)], n(6) as usize, n(7) as usize), &mut s) }
        return;
    }
    let b = std::fs::read(&a[2]).unwrap();
    let d = b.windows(4).position(|w| w == b"data").unwrap() + 8;
    let x: Vec<i16> = b[d..].chunks_exact(2).map(|c| i16::from_le_bytes([c[0], c[1]])).collect();
    let (t, mut v, mut j) = (p.atelier(n(5), false), voix::Analyseur::default(), marionnette::joue::Joue::new(&p, 7));
    let (mut img, mut fait) = (0, 0usize);
    let t0 = std::time::Instant::now(); let mut calc = 0.0;
    while fait < x.len() {
        let but = ((img + 1) * 16000 / p.fiche.ips as usize).min(x.len());
        while fait + 320 <= but { v.pousse(&x[fait..fait + 320]); fait += 320 }
        if but == x.len() { fait = but }
        let i = j.suite(img as f64 / p.fiche.ips as f64, v.etat(), v.forme());
        let t1 = std::time::Instant::now();
        let r = t.image(j.nom(i.scene), i.i as usize, i.yeux as usize, i.bouche as usize, [n(6), n(7)], n(3) as usize, n(4) as usize);
        calc += t1.elapsed().as_secs_f64();
        sort(r, &mut s);
        img += 1;
    }
    eprintln!("{img} images, {:.2} ms de calcul par image ({:.1} s en tout)", calc * 1000.0 / img as f64, t0.elapsed().as_secs_f64());
}

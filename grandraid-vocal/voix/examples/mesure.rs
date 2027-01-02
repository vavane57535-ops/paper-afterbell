//! Passe de vrais enregistrements (wav mono 16 kHz) dans le détecteur : `mesure [-t] fichiers…`
use voix::*;
fn lit(p: &str) -> Vec<i16> {
    let b = std::fs::read(p).unwrap(); let mut i = 12;
    while i + 8 < b.len() { let n = u32::from_le_bytes(b[i + 4..i + 8].try_into().unwrap()) as usize; if &b[i..i + 4] == b"data" { let f = (i + 8 + n).min(b.len()); return b[i + 8..f].chunks_exact(2).map(|c| i16::from_le_bytes([c[0], c[1]])).collect() } i += 8 + n + (n & 1) }
    vec![]
}
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect(); let temps = a.iter().any(|x| x == "-t");
    println!("{:<30}{:>6}{:>7}{:>7}{:>7}{:>7} |{:>6}{:>6}{:>6}{:>6}{:>7}{:>6}{:>6}", "fichier", "s", "parle", "crie", "souffl", "rien", "dB", "voix", "note", "graves", "plat", "effort", "habit");
    for p in a.iter().filter(|x| *x != "-t") {
        let x = lit(p); let mut an = Analyseur::default(); let mut n = [0usize; 4]; let mut t = String::new(); let mut s = [0f32; 6]; let mut k = 0f32;
        an.silence(500);
        for (i, c) in x.chunks(320).enumerate() {
            an.pousse(c); let e = an.etat(); n[e as usize] += 1;
            if an.m.db > -45.0 { k += 1.0; for (a, b) in s.iter_mut().zip([an.m.db, an.m.voix, an.m.note, an.m.graves, an.m.plat, an.m.effort]) { *a += b } }
            if i % 5 == 4 { t.push(match e { Etat::Silence => '·', Etat::Parle => match an.forme() { Forme::Fermee => '-', Forme::Petite => 'p', Forme::Grande => 'P', Forme::Ronde => 'o' }, Etat::Crie => '!', Etat::Souffle => '~' }) }
        }
        let tot = n.iter().sum::<usize>().max(1) as f32; let nom = p.rsplit('/').next().unwrap().trim_end_matches(".wav");
        println!("{:<30}{:>6.1}{:>6.0}%{:>6.0}%{:>6.0}%{:>6.0}% |{:>6.1}{:>6.2}{:>6.2}{:>6.2}{:>7.3}{:>6.1}{:>6.1}", nom, x.len() as f32 / 16000.0, n[1] as f32 / tot * 100.0, n[2] as f32 / tot * 100.0, n[3] as f32 / tot * 100.0, n[0] as f32 / tot * 100.0, s[0] / k, s[1] / k, s[2] / k, s[3] / k, s[4] / k, s[5] / k, an.habitude);
        if temps { println!("   {t}") }
    }
}

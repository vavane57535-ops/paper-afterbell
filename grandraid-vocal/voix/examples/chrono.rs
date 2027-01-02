//! Suite des états toutes les 20 ms (etat forme ouverture), pour fabriquer les aperçus.
fn main() {
    let b = std::fs::read(std::env::args().nth(1).unwrap()).unwrap();
    let d = b.windows(4).position(|w| w == b"data").unwrap() + 8;
    let x: Vec<i16> = b[d..].chunks_exact(2).map(|c| i16::from_le_bytes([c[0], c[1]])).collect();
    let mut a = voix::Analyseur::default();
    for c in x.chunks(320) { a.pousse(c); println!("{} {} {:.2}", a.etat() as u8, a.forme() as u8, a.ouverture()) }
}

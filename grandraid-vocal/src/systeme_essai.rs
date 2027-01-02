//! Version sans fenêtres (Linux) : sert seulement à essayer la page des réglages pendant le développement.
use crate::salon::Partage;
use std::sync::Arc;
pub fn seule_instance() -> bool { true }
pub fn dechiffre(s: &str) -> Option<String> { Some(s.to_string()) }
pub fn chiffre(s: &str) -> Option<String> { Some(s.to_string()) }
pub fn demarrage(_: bool) {}
pub fn micro(_: &Arc<Partage>, _: bool) -> Result<(), String> { Err("pas de micro ici".into()) }
pub fn usage() -> (f64, u64) { (0.0, 0) }
pub fn ouvre_dossier(_: &std::path::Path) {}
pub fn boucle(p: Arc<Partage>, adresse: String, _: bool) { println!("{adresse}"); while !p.fin.load(std::sync::atomic::Ordering::Relaxed) { std::thread::sleep(std::time::Duration::from_millis(200)) } }
pub fn ecrans() -> Vec<[i32; 4]> { vec![[0, 0, 1920, 1080]] }
pub fn premier_plan() -> [i32; 4] { [0, 0, 1920, 1080] }
pub fn en_jeu() -> bool { false }
pub fn fil_discret() {}
pub fn telecharge(_: &std::path::Path) -> bool { false }
pub fn dossiers_videos() -> Vec<std::path::PathBuf> { std::env::var_os("GRANDRAID_VIDEOS").map(|d| d.into()).into_iter().collect() }
/// Sous Windows c'est le système qui prévient ; ici on regarde de temps en temps.
pub fn guette(d: std::path::PathBuf, tx: std::sync::mpsc::Sender<std::path::PathBuf>) {
    std::thread::spawn(move || { let liste = |d: &std::path::Path| std::fs::read_dir(d).into_iter().flatten().flatten().map(|f| f.path()).collect::<std::collections::HashSet<_>>(); let mut vus = liste(&d); loop { std::thread::sleep(std::time::Duration::from_millis(200)); let n = liste(&d); for f in n.difference(&vus) { if tx.send(f.clone()).is_err() { return } } vus = n } });
}
pub fn accorde_micro(_: &Arc<Partage>) {}
pub fn micros() -> Vec<String> { vec!["Micro bleu".into(), "Casque".into()] }
pub fn son_de(_: u32) -> Result<tokio::sync::mpsc::Receiver<Vec<i16>>, String> { Err("pas de son ici".into()) }

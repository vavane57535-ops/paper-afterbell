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
pub fn accorde_micro(_: &Arc<Partage>) {}
pub fn micros() -> Vec<String> { vec!["Micro bleu".into(), "Casque".into()] }
pub fn son_de(_: u32) -> Result<tokio::sync::mpsc::Receiver<Vec<i16>>, String> { Err("pas de son ici".into()) }

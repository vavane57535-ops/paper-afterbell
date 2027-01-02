#![cfg_attr(all(windows, not(debug_assertions)), windows_subsystem = "windows")]
mod anime;
mod clips;
mod config;
mod discord;
mod film;
mod habit;
mod local;
mod page;
mod peintre;
mod perso;
mod salon;
mod skin;
#[cfg(windows)]
mod ecran;
#[cfg(windows)]
mod micro;
#[cfg(windows)]
mod sortie;
#[cfg(windows)]
mod systeme;
#[cfg(not(windows))]
#[path = "systeme_essai.rs"]
mod systeme;

use std::sync::{atomic::Ordering::Relaxed, Arc};

/// Messages des bibliothèques Discord (avertissements seulement) -> journal.
struct VersJournal(Arc<salon::Partage>);
impl std::io::Write for VersJournal {
    fn write(&mut self, b: &[u8]) -> std::io::Result<usize> { let t = String::from_utf8_lossy(b); self.0.note(t.trim().chars().take(400).collect::<String>()); Ok(b.len()) }
    fn flush(&mut self) -> std::io::Result<()> { Ok(()) }
}

fn main() {
    if !systeme::seule_instance() { return }
    let c = config::Config::charge();
    let premiere = c.jeton.is_empty();
    let jeton = systeme::dechiffre(&c.jeton).unwrap_or_default();
    let p = Arc::new(salon::Partage::new(c, jeton));
    p.note(format!("Grand Raid Vocal {}", env!("CARGO_PKG_VERSION")));
    let j = p.clone();
    tracing_subscriber::fmt().with_ansi(false).without_time().with_max_level(tracing_subscriber::filter::LevelFilter::WARN).with_writer(move || VersJournal(j.clone())).init();
    let adresse = match page::demarre(p.clone()) { Ok(a) => a, Err(e) => { p.note(format!("page des réglages impossible : {e}")); String::new() } };
    // pour les essais automatiques : où est la page
    if let Some(f) = std::env::var_os("GRANDRAID_ADRESSE") { let _ = std::fs::write(f, &adresse); }
    let q = p.clone();
    std::thread::Builder::new().name("discord".into()).spawn(move || {
        let r = tokio::runtime::Builder::new_multi_thread().worker_threads(2).enable_all().build().expect("tokio");
        r.block_on(async move { tokio::select! { _ = discord::tourne(q.clone()) => {}, _ = local::tourne(q.clone()) => {}, _ = async { while !q.fin.load(Relaxed) { tokio::time::sleep(std::time::Duration::from_millis(300)).await; q.sauve_si_besoin(false); systeme::accorde_micro(&q) } } => {} } });
    }).expect("fil discord");
    let q = p.clone();
    std::thread::Builder::new().name("clips".into()).spawn(move || clips::tourne(q)).expect("fil clips");
    let discret = std::env::args().any(|a| a == "--discret");
    systeme::boucle(p.clone(), adresse, premiere || !discret);
    p.fin.store(true, Relaxed);
    p.sauve_si_besoin(true);
}

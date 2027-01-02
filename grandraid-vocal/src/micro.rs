//! Ton micro : pour que ton perso parle en même temps que toi, ou pour essayer sans Discord. Rien n'est gardé ni envoyé.
//! N'écoute que pendant un appel, micro ouvert dans Discord, et seulement si le réglage est coché.

use crate::salon::{MonMicro, Oreille, Partage, MICRO};
use std::{ptr::{null, null_mut}, sync::{atomic::{AtomicBool, Ordering::Relaxed}, mpsc::Sender, Arc}};
use windows_sys::Win32::{Foundation::CloseHandle, Media::Audio::*, System::Threading::{CreateEventW, WaitForSingleObject}};

pub fn micro(p: &Arc<Partage>, oui: bool) -> Result<(), String> {
    if !oui { p.micro.store(false, Relaxed); return Ok(()) }
    if p.micro.swap(true, Relaxed) { return Ok(()) }
    let (tx, rx) = std::sync::mpsc::channel();
    let q = p.clone();
    std::thread::spawn(move || {
        {
            let mut c = q.config.lock();
            let perso = q.moi_dans(&c).and_then(|m| c.gens.get(&m.to_string())?.perso.clone()).unwrap_or_else(|| "evan".into());
            c.gens.entry(MICRO.to_string()).or_default().perso.get_or_insert(perso);
        }
        q.arrive(MICRO, "Mon micro", false, false);
        let mut o = Oreille::default();
        let r = ecoute(&choisi(&q), &tx, || q.micro.load(Relaxed) && !q.fin.load(Relaxed), |s| o.recoit(&q, MICRO, Some(s)));
        q.micro.store(false, Relaxed);
        q.part(MICRO);
        if let Err(e) = r { let _ = tx.send(Err(e)); }
    });
    rx.recv().unwrap_or_else(|_| Err("micro indisponible".into()))
}

/// Ouvre ton micro quand ça sert, le referme dès que ça ne sert plus (appelé trois fois par seconde).
pub fn accorde(p: &Arc<Partage>) {
    static EN_COURS: AtomicBool = AtomicBool::new(false);
    static PAUSE: std::sync::atomic::AtomicU32 = std::sync::atomic::AtomicU32::new(0);
    if !MonMicro::utile(p) { return }
    if PAUSE.load(Relaxed) > 0 { PAUSE.fetch_sub(1, Relaxed); return }
    if EN_COURS.swap(true, Relaxed) { return }
    let q = p.clone();
    std::thread::spawn(move || {
        let (tx, _rx) = std::sync::mpsc::channel();
        let (nom, mut m) = (choisi(&q), MonMicro::new(&q));
        let mut n = 0;
        let r = ecoute(&nom, &tx, || { n += 1; !q.fin.load(Relaxed) && (n % 20 != 0 || (MonMicro::utile(&q) && choisi(&q) == nom)) }, |s| m.recoit(&q, s));
        m.fini(&q);
        if r.is_err() { PAUSE.store(200, Relaxed) } // micro refusé par Windows : on réessaiera dans une minute
        EN_COURS.store(false, Relaxed);
    });
}

/// Le micro des réglages, sinon celui choisi dans Discord, sinon celui de Windows (vide).
fn choisi(p: &Partage) -> String { let n = p.config.lock().micro_nom.clone(); if n.is_empty() { p.micro_discord.lock().clone().unwrap_or_default() } else { n } }
/// Windows coupe ces noms à 31 lettres.
pub fn micros() -> Vec<String> { unsafe { (0..waveInGetNumDevs()).filter_map(|i| { let mut c: WAVEINCAPSW = std::mem::zeroed(); if waveInGetDevCapsW(i as usize, &mut c, size_of::<WAVEINCAPSW>() as u32) != 0 { return None } let n = c.szPname; Some(String::from_utf16_lossy(&n).trim_end_matches('\0').split('\0').next().unwrap_or("").to_string()) }).collect() } }

fn ecoute(nom: &str, pret: &Sender<Result<(), String>>, mut encore: impl FnMut() -> bool, mut recoit: impl FnMut(&[i16])) -> Result<(), String> {
    const N: usize = 160; // 10 ms
    unsafe {
        let ev = CreateEventW(null(), 0, 0, null());
        let f = WAVEFORMATEX { wFormatTag: WAVE_FORMAT_PCM as u16, nChannels: 1, nSamplesPerSec: 16000, nAvgBytesPerSec: 32000, nBlockAlign: 2, wBitsPerSample: 16, cbSize: 0 };
        let quel = if nom.is_empty() { None } else { micros().iter().position(|m| !m.is_empty() && (nom.starts_with(m.as_str()) || m.starts_with(nom))) };
        let mut w: HWAVEIN = null_mut();
        if waveInOpen(&mut w, quel.map_or(WAVE_MAPPER, |i| i as u32), &f, ev as usize, 0, CALLBACK_EVENT) != 0 { CloseHandle(ev); return Err("Windows ne donne pas accès au micro. Vérifie qu'il est branché, et Paramètres > Confidentialité > Microphone.".into()) }
        let mut sons = vec![[0i16; N]; 10];
        let mut tetes: Vec<WAVEHDR> = sons.iter_mut().map(|s| { let mut h: WAVEHDR = std::mem::zeroed(); h.lpData = s.as_mut_ptr() as *mut u8; h.dwBufferLength = 2 * N as u32; h }).collect();
        let n = size_of::<WAVEHDR>() as u32;
        for h in tetes.iter_mut() { waveInPrepareHeader(w, h, n); waveInAddBuffer(w, h, n); }
        waveInStart(w);
        let _ = pret.send(Ok(()));
        let mut i = 0;
        while encore() {
            WaitForSingleObject(ev, 200);
            while std::ptr::read_unaligned(std::ptr::addr_of!(tetes[i].dwFlags)) & WHDR_DONE != 0 {
                let k = (tetes[i].dwBytesRecorded as usize / 2).min(N);
                recoit(&sons[i][..k]);
                waveInAddBuffer(w, &mut tetes[i], n);
                i = (i + 1) % tetes.len();
            }
        }
        waveInReset(w);
        for h in tetes.iter_mut() { waveInUnprepareHeader(w, h, n); }
        waveInClose(w);
        CloseHandle(ev);
    }
    Ok(())
}

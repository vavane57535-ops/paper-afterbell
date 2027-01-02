//! Essai avec le micro du PC, sans Discord. N'écoute que si on le demande dans les réglages ; rien n'est gardé.

use crate::salon::{Oreille, Partage, MICRO};
use std::{ptr::{null, null_mut}, sync::{atomic::Ordering::Relaxed, Arc}};
use windows_sys::Win32::{Foundation::CloseHandle, Media::Audio::*, System::Threading::{CreateEventW, WaitForSingleObject}};

pub fn micro(p: &Arc<Partage>, oui: bool) -> Result<(), String> {
    if !oui { p.micro.store(false, Relaxed); return Ok(()) }
    if p.micro.swap(true, Relaxed) { return Ok(()) }
    let (tx, rx) = std::sync::mpsc::channel();
    let q = p.clone();
    std::thread::spawn(move || { let r = ecoute(&q, &tx); q.micro.store(false, Relaxed); q.part(MICRO); if let Err(e) = r { let _ = tx.send(Err(e)); } });
    rx.recv().unwrap_or_else(|_| Err("micro indisponible".into()))
}

fn ecoute(p: &Arc<Partage>, pret: &std::sync::mpsc::Sender<Result<(), String>>) -> Result<(), String> {
    unsafe {
        let ev = CreateEventW(null(), 0, 0, null());
        let f = WAVEFORMATEX { wFormatTag: WAVE_FORMAT_PCM as u16, nChannels: 1, nSamplesPerSec: 16000, nAvgBytesPerSec: 32000, nBlockAlign: 2, wBitsPerSample: 16, cbSize: 0 };
        let mut w: HWAVEIN = null_mut();
        if waveInOpen(&mut w, WAVE_MAPPER, &f, ev as usize, 0, CALLBACK_EVENT) != 0 { CloseHandle(ev); return Err("Windows ne donne pas accès au micro. Vérifie qu'il est branché, et Paramètres > Confidentialité > Microphone.".into()) }
        let mut sons = vec![[0i16; 320]; 6];
        let mut tetes: Vec<WAVEHDR> = sons.iter_mut().map(|s| { let mut h: WAVEHDR = std::mem::zeroed(); h.lpData = s.as_mut_ptr() as *mut u8; h.dwBufferLength = 640; h }).collect();
        let n = size_of::<WAVEHDR>() as u32;
        for h in tetes.iter_mut() { waveInPrepareHeader(w, h, n); waveInAddBuffer(w, h, n); }
        {
            let mut c = p.config.lock();
            let perso = c.moi.clone().and_then(|m| c.gens.get(&m)?.perso.clone()).unwrap_or_else(|| "evan".into());
            c.gens.entry(MICRO.to_string()).or_default().perso.get_or_insert(perso);
        }
        p.arrive(MICRO, "Mon micro", false, false);
        waveInStart(w);
        let _ = pret.send(Ok(()));
        let (mut o, mut i) = (Oreille::default(), 0);
        while p.micro.load(Relaxed) && !p.fin.load(Relaxed) {
            WaitForSingleObject(ev, 200);
            while std::ptr::read_unaligned(std::ptr::addr_of!(tetes[i].dwFlags)) & WHDR_DONE != 0 {
                let k = (tetes[i].dwBytesRecorded as usize / 2).min(320);
                o.recoit(p, MICRO, Some(&sons[i][..k]));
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

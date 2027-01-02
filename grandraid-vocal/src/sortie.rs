//! Le son que Discord joue sur ce PC (et lui seul : ni le jeu, ni la musique), pour les appels où le bot ne peut pas entrer.
//! Demande Windows 10 version 2004 ou plus récent.

use std::{collections::VecDeque, ffi::c_void};
use tokio::sync::mpsc::{channel, Receiver, Sender};
use windows_sys::Win32::{Foundation::{CloseHandle, INVALID_HANDLE_VALUE}, System::{Diagnostics::ToolHelp::*, Pipes::GetNamedPipeServerProcessId}};

pub fn au_bout(t: *mut c_void) -> u32 { let mut p = 0; unsafe { GetNamedPipeServerProcessId(t, &mut p); } p }

/// Discord est fait de plusieurs programmes : on remonte au premier.
fn racine(pid: u32) -> u32 {
    let mut v = vec![];
    unsafe {
        let s = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
        if s == INVALID_HANDLE_VALUE { return pid }
        let mut e: PROCESSENTRY32W = std::mem::zeroed();
        e.dwSize = size_of::<PROCESSENTRY32W>() as u32;
        let mut ok = Process32FirstW(s, &mut e);
        while ok != 0 { v.push((e.th32ProcessID, e.th32ParentProcessID, e.szExeFile)); ok = Process32NextW(s, &mut e) }
        CloseHandle(s);
    }
    let mut p = pid;
    for _ in 0..8 { let Some(a) = v.iter().find(|x| x.0 == p) else { break }; match v.iter().find(|x| x.0 == a.1 && x.0 != p && x.2 == a.2) { Some(b) => p = b.0, None => break } }
    p
}

/// Morceaux de 20 ms, mono 16 kHz. S'arrête tout seul quand plus personne ne les prend.
pub fn son_de(pid: u32) -> Result<Receiver<Vec<i16>>, String> {
    if pid == 0 { return Err("programme introuvable".into()) }
    let (tx, rx) = channel(6);
    let (pret, attend) = std::sync::mpsc::channel();
    std::thread::Builder::new().name("son".into()).spawn(move || if let Err(e) = capte(racine(pid), &tx, &pret) { let _ = pret.send(Err(e)); }).map_err(|e| e.to_string())?;
    attend.recv_timeout(std::time::Duration::from_secs(4)).unwrap_or_else(|_| Err("Windows ne répond pas".into())).map(|_| rx)
}
fn capte(pid: u32, tx: &Sender<Vec<i16>>, pret: &std::sync::mpsc::Sender<Result<(), String>>) -> Result<(), String> {
    use wasapi::*;
    let m = |e: WasapiError| e.to_string();
    #[allow(deprecated)] let _ = initialize_mta();
    let f = WaveFormat::new(32, 32, SampleType::Float, 48000, 2, None);
    let mut c = AudioClient::new_application_loopback_client(pid, true).join().map_err(m)?;
    c.initialize_client(&f, Direction::Capture, StreamMode::EventsShared { autoconvert: true, buffer_duration_hns: 200_000 }, None).map_err(m)?;
    let ev = c.set_get_eventhandle().map_err(m)?;
    let k = c.get_audiocaptureclient().map_err(m)?;
    c.start_stream().map_err(m)?;
    let _ = pret.send(Ok(()));
    let (mut o, mut r, mut b): (VecDeque<u8>, Reduit, Vec<i16>) = Default::default();
    while !tx.is_closed() {
        if ev.wait_for_event(300).is_err() { continue } // Discord ne joue rien
        while k.get_next_packet_size().map_err(m)?.unwrap_or(0) > 0 { k.read_from_device_to_deque(&mut o).map_err(m)?; }
        let n = o.len() / 8 * 8;
        for x in o.drain(..n).collect::<Vec<u8>>().chunks_exact(8) { let v = |i: usize| f32::from_le_bytes(x[i..i + 4].try_into().unwrap()); if let Some(s) = r.pousse((v(0) + v(4)) / 2.0) { b.push((s * 32767.0) as i16) } }
        while b.len() >= 320 { let s: Vec<i16> = b.drain(..320).collect(); let _ = tx.try_send(s); } // si l'appli est en retard, on saute plutôt que d'accumuler du délai
    }
    let _ = c.stop_stream();
    Ok(())
}
/// 48 kHz -> 16 kHz : filtre passe-bas puis un point sur trois.
struct Reduit { z: [f32; 33], i: usize, c: [f32; 33], n: u8 }
impl Default for Reduit {
    fn default() -> Self {
        let mut c: [f32; 33] = std::array::from_fn(|i| { let x = i as f32 - 16.0; let s = if x == 0.0 { 1.0 } else { let a = std::f32::consts::PI * x * 0.3; a.sin() / a }; s * (0.54 + 0.46 * (std::f32::consts::PI * x / 16.0).cos()) });
        let t: f32 = c.iter().sum(); c.iter_mut().for_each(|v| *v /= t);
        Self { z: [0.0; 33], i: 0, c, n: 0 }
    }
}
impl Reduit {
    fn pousse(&mut self, v: f32) -> Option<f32> {
        self.z[self.i] = v; self.i = (self.i + 1) % 33; self.n += 1;
        if self.n < 3 { return None }
        self.n = 0;
        Some((0..33).map(|k| self.z[(self.i + k) % 33] * self.c[k]).sum::<f32>().clamp(-1.0, 1.0))
    }
}

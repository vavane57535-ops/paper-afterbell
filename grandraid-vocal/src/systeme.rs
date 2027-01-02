//! Petits services Windows : une seule instance, coffre du jeton, démarrage automatique, ouverture de la page.

use crate::salon::Partage;
use std::{ffi::c_void, path::Path, ptr::{null, null_mut}, sync::Arc};
use windows_sys::Win32::{Foundation::*, Security::Cryptography::*, System::{ProcessStatus::*, Registry::*, Threading::*}, UI::{Shell::ShellExecuteW, WindowsAndMessaging::*}};

pub fn l(s: &str) -> Vec<u16> { s.encode_utf16().chain([0]).collect() }

/// Un deuxième lancement ouvre juste les réglages du premier.
pub fn seule_instance() -> bool {
    unsafe {
        CreateMutexW(null(), 0, l("GrandRaidVocal-une-seule-fois").as_ptr()); // gardé jusqu'à la fin du programme
        if GetLastError() != ERROR_ALREADY_EXISTS { return true }
        let h = FindWindowW(l(crate::ecran::CLASSE_MAITRE).as_ptr(), null());
        if !h.is_null() { AllowSetForegroundWindow(ASFW_ANY); PostMessageW(h, crate::ecran::WM_OUVRE, 0, 0); }
        false
    }
}

/// Le jeton est chiffré par Windows (DPAPI) : seul ce compte, sur ce PC, peut le relire.
pub fn chiffre(s: &str) -> Option<String> { coffre(s.as_bytes(), true).map(|v| v.iter().map(|o| format!("{o:02x}")).collect()) }
pub fn dechiffre(s: &str) -> Option<String> {
    if s.is_empty() || s.len() % 2 != 0 || !s.is_ascii() { return None }
    let o: Option<Vec<u8>> = (0..s.len()).step_by(2).map(|i| u8::from_str_radix(&s[i..i + 2], 16).ok()).collect();
    String::from_utf8(coffre(&o?, false)?).ok()
}
fn coffre(d: &[u8], fermer: bool) -> Option<Vec<u8>> {
    unsafe {
        let e = CRYPT_INTEGER_BLOB { cbData: d.len() as u32, pbData: d.as_ptr() as *mut u8 };
        let mut s = CRYPT_INTEGER_BLOB { cbData: 0, pbData: null_mut() };
        let ok = if fermer { CryptProtectData(&e, null(), null(), null(), null(), CRYPTPROTECT_UI_FORBIDDEN, &mut s) } else { CryptUnprotectData(&e, null_mut(), null(), null(), null(), CRYPTPROTECT_UI_FORBIDDEN, &mut s) };
        if ok == 0 || s.pbData.is_null() { return None }
        let v = std::slice::from_raw_parts(s.pbData, s.cbData as usize).to_vec();
        LocalFree(s.pbData as *mut c_void);
        Some(v)
    }
}

pub fn demarrage(oui: bool) {
    let (cle, nom) = (l(r"Software\Microsoft\Windows\CurrentVersion\Run"), l("GrandRaidVocal"));
    unsafe {
        let mut k: HKEY = null_mut();
        if RegOpenKeyExW(HKEY_CURRENT_USER, cle.as_ptr(), 0, KEY_SET_VALUE, &mut k) != 0 { return }
        if oui {
            if let Ok(e) = std::env::current_exe() { let v = l(&format!("\"{}\" --discret", e.display())); RegSetValueExW(k, nom.as_ptr(), 0, REG_SZ, v.as_ptr() as *const u8, (v.len() * 2) as u32); }
        } else { RegDeleteValueW(k, nom.as_ptr()); }
        RegCloseKey(k);
    }
}

/// Demande à Windows de faire tourner l'appli au ralenti sur les petits cœurs : les gros restent au jeu.
pub fn eco() {
    let e = PROCESS_POWER_THROTTLING_STATE { Version: PROCESS_POWER_THROTTLING_CURRENT_VERSION, ControlMask: PROCESS_POWER_THROTTLING_EXECUTION_SPEED, StateMask: PROCESS_POWER_THROTTLING_EXECUTION_SPEED };
    unsafe { SetProcessInformation(GetCurrentProcess(), ProcessPowerThrottling, &e as *const _ as *const c_void, size_of_val(&e) as u32); }
}

/// Processeur (secondes de calcul depuis le début) et mémoire (octets) de l'appli.
pub fn usage() -> (f64, u64) {
    unsafe {
        let mut t: [FILETIME; 4] = std::mem::zeroed();
        GetProcessTimes(GetCurrentProcess(), &mut t[0], &mut t[1], &mut t[2], &mut t[3]);
        let s = |f: &FILETIME| ((f.dwHighDateTime as u64) << 32 | f.dwLowDateTime as u64) as f64 / 1e7;
        let mut m: PROCESS_MEMORY_COUNTERS = std::mem::zeroed();
        m.cb = size_of::<PROCESS_MEMORY_COUNTERS>() as u32;
        K32GetProcessMemoryInfo(GetCurrentProcess(), &mut m, m.cb);
        (s(&t[2]) + s(&t[3]), m.WorkingSetSize as u64)
    }
}

/// Les images se préparent quand le processeur n'a rien de mieux à faire : le jeu passe toujours avant.
pub fn fil_discret() { unsafe { SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_LOWEST); } }

fn lance(quoi: &str, avec: Option<&str>) -> bool {
    let a = avec.map(l);
    unsafe { ShellExecuteW(null_mut(), l("open").as_ptr(), l(quoi).as_ptr(), a.as_ref().map_or(null(), |a| a.as_ptr()), null(), SW_SHOWNORMAL) as isize > 32 }
}
pub fn ouvre_dossier(d: &Path) { lance(&d.display().to_string(), None); }
/// Petite fenêtre Edge sans barre d'adresse (présent sur tous les Windows 10 et 11), sinon le navigateur habituel.
pub fn ouvre_page(adresse: &str) { if !lance("msedge.exe", Some(&format!("--app={adresse} --window-size=1100,860"))) { lance(adresse, None); } }

pub fn micro(p: &Arc<Partage>, oui: bool) -> Result<(), String> { crate::micro::micro(p, oui) }
pub use crate::{micro::{accorde as accorde_micro, micros}, sortie::{au_bout, son_de}};
pub fn boucle(p: Arc<Partage>, adresse: String, ouvrir: bool) { crate::ecran::boucle(p, adresse, ouvrir) }

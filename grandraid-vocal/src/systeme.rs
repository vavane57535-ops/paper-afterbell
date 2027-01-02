//! Petits services Windows : une seule instance, coffre du jeton, démarrage automatique, ouverture de la page.

use crate::salon::Partage;
use std::{ffi::c_void, path::Path, ptr::{null, null_mut}, sync::Arc};
use windows_sys::Win32::{Foundation::*, Graphics::Gdi::*, Storage::FileSystem::*, Security::Cryptography::*, System::{ProcessStatus::*, Registry::*, Threading::*}, UI::{Shell::*, WindowsAndMessaging::*}};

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

// ---- pour les clips
unsafe extern "system" fn un_ecran(h: HMONITOR, _: HDC, _: *mut RECT, v: LPARAM) -> i32 {
    let mut i: MONITORINFO = std::mem::zeroed(); i.cbSize = size_of::<MONITORINFO>() as u32;
    if GetMonitorInfoW(h, &mut i) != 0 { let r = i.rcMonitor; (*(v as *mut Vec<[i32; 4]>)).push([r.left, r.top, r.right - r.left, r.bottom - r.top]) }
    1
}
pub fn ecrans() -> Vec<[i32; 4]> { let mut v: Vec<[i32; 4]> = vec![]; unsafe { EnumDisplayMonitors(null_mut(), null(), Some(un_ecran), &mut v as *mut _ as isize); } v }
/// L'intérieur de la fenêtre de devant, en points de l'écran
pub fn premier_plan() -> [i32; 4] {
    unsafe {
        let h = GetForegroundWindow();
        let (mut r, mut p): (RECT, POINT) = (std::mem::zeroed(), POINT { x: 0, y: 0 });
        if h.is_null() || GetClientRect(h, &mut r) == 0 || ClientToScreen(h, &mut p) == 0 { return [0; 4] }
        [p.x, p.y, r.right, r.bottom]
    }
}
/// Une fenêtre (autre que le bureau) remplit tout un écran : on est sûrement en jeu.
pub fn en_jeu() -> bool {
    unsafe {
        let h = GetForegroundWindow();
        if h.is_null() || h == GetShellWindow() || h == GetDesktopWindow() { return false }
        let mut c = [0u16; 64];
        let n = GetClassNameW(h, c.as_mut_ptr(), 64).max(0) as usize;
        if ["WorkerW", "Progman"].contains(&String::from_utf16_lossy(&c[..n]).as_str()) { return false }
    }
    let f = premier_plan();
    ecrans().iter().any(|e| f[0] <= e[0] && f[1] <= e[1] && f[0] + f[2] >= e[0] + e[2] && f[1] + f[3] >= e[1] + e[3])
}
/// Venu d'internet (marque posée par les navigateurs) : ce n'est pas un clip à nous.
pub fn telecharge(f: &Path) -> bool { let mut s = f.as_os_str().to_os_string(); s.push(":Zone.Identifier"); std::fs::File::open(s).is_ok() }
pub fn dossiers_videos() -> Vec<std::path::PathBuf> {
    use std::os::windows::ffi::OsStringExt;
    let mut v = vec![];
    unsafe {
        let mut p: *mut u16 = null_mut();
        if SHGetKnownFolderPath(&FOLDERID_Videos, 0, null_mut(), &mut p) == 0 && !p.is_null() {
            let n = (0..).take_while(|i| *p.add(*i) != 0).count();
            v.push(std::path::PathBuf::from(std::ffi::OsString::from_wide(std::slice::from_raw_parts(p, n))));
            windows_sys::Win32::System::Com::CoTaskMemFree(p as *const c_void);
        }
    }
    // Medal range ses clips à la racine du disque
    v.extend(('C'..='H').map(|d| std::path::PathBuf::from(format!("{d}:\\Medal"))).filter(|d| d.is_dir()));
    v
}
/// Windows nous réveille quand un fichier arrive dans ce dossier ou un de ses sous-dossiers.
pub fn guette(d: std::path::PathBuf, tx: std::sync::mpsc::Sender<std::path::PathBuf>) {
    let _ = std::thread::Builder::new().name("dossier".into()).stack_size(128 << 10).spawn(move || unsafe {
        let h = CreateFileW(l(&d.display().to_string()).as_ptr(), FILE_LIST_DIRECTORY, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, null(), OPEN_EXISTING, FILE_FLAG_BACKUP_SEMANTICS, null_mut());
        if h == INVALID_HANDLE_VALUE { return }
        let mut b = vec![0u32; 8192];
        loop {
            let mut n = 0u32;
            if ReadDirectoryChangesW(h, b.as_mut_ptr() as *mut c_void, 32768, 1, FILE_NOTIFY_CHANGE_FILE_NAME, &mut n, null_mut(), None) == 0 { break }
            let mut i = 0usize;
            while n > 0 {
                let e = (b.as_ptr() as *const u8).add(i) as *const FILE_NOTIFY_INFORMATION;
                let nom = String::from_utf16_lossy(std::slice::from_raw_parts((*e).FileName.as_ptr(), (*e).FileNameLength as usize / 2));
                if ((*e).Action == FILE_ACTION_ADDED || (*e).Action == FILE_ACTION_RENAMED_NEW_NAME) && tx.send(d.join(nom)).is_err() { return }
                if (*e).NextEntryOffset == 0 { break }
                i += (*e).NextEntryOffset as usize;
            }
        }
    });
}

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

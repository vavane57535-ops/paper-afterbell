//! Les persos à l'écran : une petite fenêtre transparente par perso, toujours au-dessus, que les clics traversent.
//! Rien n'est injecté dans le jeu. Le fil dort tant que personne ne parle ; parler = échanger une image déjà prête
//! et déplacer la fenêtre de quelques pixels.

use crate::{anime::{Anime, Style}, config::{Afficher, SiMuet}, perso::{self, Cadrage, Demande, Jeu, Source, Texte}, salon::{Partage, MICRO}, systeme::{self, l}};
use std::{cell::RefCell, ffi::c_void, ptr::{null, null_mut}, sync::{atomic::Ordering::Relaxed, Arc}};
use voix::Etat;
use windows_sys::Win32::{Foundation::*, Graphics::Gdi::*, System::{LibraryLoader::GetModuleHandleW, Threading::{CreateEventW, SetEvent, INFINITE}}, UI::{Accessibility::{SetWinEventHook, HWINEVENTHOOK}, Input::KeyboardAndMouse::*, Shell::*, WindowsAndMessaging::*}};

pub const CLASSE_MAITRE: &str = "GrandRaidVocalMaitre";
const CLASSE_PERSO: &str = "GrandRaidVocalPerso";
pub const WM_OUVRE: u32 = WM_APP + 2;
const WM_ICONE: u32 = WM_APP + 1;

enum Ev { Prend(HWND), Glisse(HWND), Lache(HWND), Molette(HWND, i32), Double(HWND), Menu(HWND), Icone(u32), Touche(usize), Ouvre, PremierPlan, Ecrans, IconePerdue, Fin }
// Windows rappelle ces fonctions à des moments imprévus : elles ne font que noter l'événement, la boucle s'en occupe.
thread_local! { static EVS: RefCell<Vec<Ev>> = const { RefCell::new(vec![]) }; static BARRE: std::cell::Cell<u32> = const { std::cell::Cell::new(0) }; }
fn note(e: Ev) { EVS.with(|v| v.borrow_mut().push(e)) }

unsafe extern "system" fn proc_perso(h: HWND, m: u32, w: WPARAM, lp: LPARAM) -> LRESULT {
    match m {
        WM_MOUSEACTIVATE => return MA_NOACTIVATE as LRESULT,
        WM_LBUTTONDOWN => { SetCapture(h); note(Ev::Prend(h)) }
        WM_MOUSEMOVE => if w & 1 != 0 { note(Ev::Glisse(h)) },
        WM_LBUTTONUP => { ReleaseCapture(); note(Ev::Lache(h)) }
        WM_CAPTURECHANGED => note(Ev::Lache(h)),
        WM_LBUTTONDBLCLK => note(Ev::Double(h)),
        WM_RBUTTONUP => note(Ev::Menu(h)),
        WM_MOUSEWHEEL => note(Ev::Molette(h, (w >> 16) as u16 as i16 as i32)),
        WM_CLOSE => {}
        _ => return DefWindowProcW(h, m, w, lp),
    }
    0
}
unsafe extern "system" fn proc_maitre(h: HWND, m: u32, w: WPARAM, lp: LPARAM) -> LRESULT {
    match m {
        WM_ICONE => note(Ev::Icone(lp as u32)),
        WM_HOTKEY => note(Ev::Touche(w)),
        WM_OUVRE => note(Ev::Ouvre),
        WM_DISPLAYCHANGE | WM_SETTINGCHANGE => { note(Ev::Ecrans); return DefWindowProcW(h, m, w, lp) }
        WM_CLOSE | WM_ENDSESSION => note(Ev::Fin),
        _ if m != 0 && m == BARRE.get() => note(Ev::IconePerdue),
        _ => return DefWindowProcW(h, m, w, lp),
    }
    0
}
unsafe extern "system" fn premier_plan(_: HWINEVENTHOOK, _: u32, _: HWND, _: i32, _: i32, _: u32, _: u32) { note(Ev::PremierPlan) }

/// Image Windows (DIB) dans laquelle on copie l'expression à montrer.
struct Toile { dc: HDC, bmp: HBITMAP, avant: HGDIOBJ, bits: *mut u32, l: usize, h: usize }
impl Toile {
    fn new(l: usize, h: usize) -> Option<Self> {
        unsafe {
            let dc = CreateCompatibleDC(null_mut());
            let mut i: BITMAPINFO = std::mem::zeroed();
            i.bmiHeader = BITMAPINFOHEADER { biSize: size_of::<BITMAPINFOHEADER>() as u32, biWidth: l as i32, biHeight: -(h as i32), biPlanes: 1, biBitCount: 32, biCompression: BI_RGB, ..std::mem::zeroed() };
            let mut bits: *mut c_void = null_mut();
            let bmp = CreateDIBSection(dc, &i, DIB_RGB_COLORS, &mut bits, null_mut(), 0);
            if bmp.is_null() || bits.is_null() { DeleteDC(dc); return None }
            let avant = SelectObject(dc, bmp);
            Some(Self { dc, bmp, avant, bits: bits as *mut u32, l, h })
        }
    }
    fn px(&mut self) -> &mut [u32] { unsafe { std::slice::from_raw_parts_mut(self.bits, self.l * self.h) } }
}
impl Drop for Toile { fn drop(&mut self) { unsafe { SelectObject(self.dc, self.avant); DeleteObject(self.bmp); DeleteDC(self.dc); } } }

/// Pseudo dessiné par Windows, rendu sous forme de masque.
fn texte(t: &str, px: i32) -> Option<Texte> {
    unsafe {
        let f = CreateFontW(-px, 0, 0, 0, FW_BOLD as i32, 0, 0, 0, DEFAULT_CHARSET as u32, 0, 0, ANTIALIASED_QUALITY as u32, 0, l("Segoe UI").as_ptr());
        let m: Vec<u16> = t.chars().take(32).collect::<String>().encode_utf16().collect();
        let mut essai = Toile::new(4, 4)?;
        let _ = essai.px();
        let a = SelectObject(essai.dc, f);
        let mut s = SIZE { cx: 0, cy: 0 };
        GetTextExtentPoint32W(essai.dc, m.as_ptr(), m.len() as i32, &mut s);
        SelectObject(essai.dc, a);
        let (w, h) = ((s.cx + 8).clamp(8, 900) as usize, (s.cy + 4).clamp(8, 200) as usize);
        let mut c = Toile::new(w, h)?;
        let a = SelectObject(c.dc, f);
        SetTextColor(c.dc, 0xFFFFFF);
        SetBkMode(c.dc, TRANSPARENT as i32);
        TextOutW(c.dc, 4, 2, m.as_ptr(), m.len() as i32);
        GdiFlush();
        SelectObject(c.dc, a);
        DeleteObject(f);
        Some(Texte { l: w, h, a: c.px().iter().map(|p| (p >> 8 & 255) as u8).collect() })
    }
}

struct Fen { h: HWND, id: u64, demande: Demande, jeu: Jeu, toile: Toile, anime: Anime, place: [i32; 2], opacite: f32, muet: bool, visible: bool, montre: Option<(u8, bool, u8)>, pos: (i32, i32), dernier: f64, parlait: f64, prise: Option<(i32, i32)> }
impl Drop for Fen { fn drop(&mut self) { unsafe { DestroyWindow(self.h); } } }

impl Fen {
    fn coin(&self, dx: f32, dy: f32) -> (i32, i32) { let t = self.demande.hauteur as f32; (self.place[0] - self.jeu.l as i32 / 2 + (dx * t).round() as i32, self.place[1] - self.jeu.h as i32 + (dy * t).round() as i32) }
    fn peint(&mut self, vue: u8, gris: bool, edition: bool, alpha: u8, (x, y): (i32, i32)) {
        let src = if gris { &self.jeu.gris } else { &self.jeu.vues[vue as usize] };
        let (w, h) = (self.toile.l, self.toile.h);
        let d = unsafe { std::slice::from_raw_parts_mut(self.toile.bits, w * h) };
        if edition {
            // cadre doré et fond léger : on voit ce qu'on attrape
            for y in 0..h { for x in 0..w {
                let bord = x < 2 || y < 2 || x + 2 >= w || y + 2 >= h;
                let (a, f) = if bord { (255, 0xFFFFC53D) } else { (46, 0x2E2E230B) };
                let s = src[y * w + x];
                let r = 255 - (s >> 24);
                let m = |k: u32| (s >> k & 255) + (f >> k & 255) * r / 255;
                let _ = a;
                d[y * w + x] = m(24) << 24 | m(16) << 16 | m(8) << 8 | m(0);
            } }
        } else { d.copy_from_slice(src) }
        let b = BLENDFUNCTION { BlendOp: AC_SRC_OVER as u8, BlendFlags: 0, SourceConstantAlpha: alpha, AlphaFormat: AC_SRC_ALPHA as u8 };
        unsafe { UpdateLayeredWindow(self.h, null_mut(), &POINT { x, y }, &SIZE { cx: w as i32, cy: h as i32 }, self.toile.dc, &POINT { x: 0, y: 0 }, 0, &b, ULW_ALPHA); }
        self.pos = (x, y);
    }
}

fn zone_travail() -> RECT { let mut r = RECT { left: 0, top: 0, right: 1280, bottom: 720 }; unsafe { SystemParametersInfoW(SPI_GETWORKAREA, 0, &mut r as *mut _ as *mut c_void, 0); } r }
/// Garde le perso attrapable si un écran a été débranché ou a changé de taille.
fn dans_l_ecran(p: [i32; 2], lg: i32, ht: i32) -> [i32; 2] {
    unsafe {
        let r = RECT { left: p[0] - lg / 4, top: p[1] - ht * 3 / 4, right: p[0] + lg / 4, bottom: p[1] - ht / 4 };
        if !MonitorFromRect(&r, MONITOR_DEFAULTTONULL).is_null() { return p }
        let mut i: MONITORINFO = std::mem::zeroed();
        i.cbSize = size_of::<MONITORINFO>() as u32;
        if GetMonitorInfoW(MonitorFromRect(&r, MONITOR_DEFAULTTONEAREST), &mut i) == 0 { return p }
        let m = i.rcWork;
        [p[0].clamp(m.left + lg / 2, (m.right - lg / 2).max(m.left + lg / 2)), p[1].clamp(m.top + ht, m.bottom.max(m.top + ht))]
    }
}
fn souris() -> (i32, i32) { let mut p = POINT { x: 0, y: 0 }; unsafe { GetCursorPos(&mut p); } (p.x, p.y) }

fn lis_touche(s: &str) -> Option<(u32, u32)> {
    let (mut m, mut k) = (MOD_NOREPEAT, 0u32);
    for t in s.split('+') {
        match t.trim().to_ascii_lowercase().as_str() {
            "ctrl" => m |= MOD_CONTROL, "shift" | "maj" => m |= MOD_SHIFT, "alt" => m |= MOD_ALT,
            t if t.len() > 1 && t.starts_with('f') => k = t[1..].parse::<u32>().ok().filter(|n| (1..=24).contains(n)).map(|n| 0x6F + n)?,
            t if t.len() == 1 => k = t.to_ascii_uppercase().as_bytes()[0] as u32,
            _ => return None,
        }
    }
    (k != 0).then_some((m, k))
}

struct Ecran { p: Arc<Partage>, adresse: String, maitre: HWND, fens: Vec<Fen>, rev: u32, edition: bool, touches: (String, String), source: Option<(String, Source)>, bulle: bool }

impl Ecran {
    fn icone(&self, op: u32) {
        unsafe {
            let mut n: NOTIFYICONDATAW = std::mem::zeroed();
            n.cbSize = size_of::<NOTIFYICONDATAW>() as u32;
            n.hWnd = self.maitre;
            n.uID = 1;
            n.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP;
            n.uCallbackMessage = WM_ICONE;
            n.hIcon = LoadIconW(GetModuleHandleW(null()), 1 as *const u16);
            if n.hIcon.is_null() { n.hIcon = LoadIconW(null_mut(), IDI_APPLICATION) }
            for (d, s) in n.szTip.iter_mut().zip(l("Grand Raid Vocal")) { *d = s }
            Shell_NotifyIconW(op, &n);
        }
    }

    /// Raccourcis, liste des persos, tailles : seulement quand quelque chose a changé.
    fn accorde(&mut self) {
        let t = self.p.t();
        let c = self.p.config.lock().clone();
        let touches = (c.touche_deplacer.clone(), c.touche_cacher.clone());
        if touches != self.touches {
            unsafe {
                for (i, s) in [(1, &touches.0), (2, &touches.1)] {
                    UnregisterHotKey(self.maitre, i);
                    match lis_touche(s) { Some((m, k)) => if RegisterHotKey(self.maitre, i, m, k) == 0 { self.p.note(format!("raccourci {s} déjà pris par un autre programme")) }, None => self.p.note(format!("raccourci {s} incompris")) }
                }
            }
            self.touches = touches;
        }
        let edition = self.p.edition.load(Relaxed);
        if edition != self.edition {
            self.edition = edition;
            for f in &mut self.fens { style(f.h, edition); f.montre = None; f.prise = None }
            if !edition { self.source = None }
        }
        let gens: Vec<(u64, String, bool)> = self.p.gens.lock().iter().map(|(i, g)| (*i, g.nom.clone(), g.muet)).collect();
        let ecran = unsafe { GetSystemMetrics(SM_CYSCREEN) }.max(480) as f32;
        let mut garde = vec![];
        for (id, nom, muet) in gens {
            let k = id.to_string();
            let g = c.gens.get(&k).cloned().unwrap_or_default();
            let moi = c.moi.as_deref() == Some(&k) || id == MICRO;
            if !g.visible || (moi && !c.montrer_moi && id != MICRO) || (muet && c.si_muet == SiMuet::Cache && !edition) { continue }
            garde.push(id);
            let hauteur = ((ecran * c.hauteur / 100.0 * g.taille) as u32).clamp(40, 2400);
            let d = Demande { cle: g.perso.clone().unwrap_or_else(|| "evan".into()), hauteur, cadrage: g.cadrage.unwrap_or(c.cadrage), miroir: g.miroir, contour: c.contour, nom: c.noms.then(|| nom.clone()) };
            let i = self.fens.iter().position(|f| f.id == id);
            if i.is_none_or(|i| self.fens[i].demande != d) {
                let Some((jeu, toile)) = self.dessine(&d) else { garde.pop(); continue };
                match i {
                    Some(i) => { let f = &mut self.fens[i]; (f.demande, f.jeu, f.toile, f.montre) = (d, jeu, toile, None) }
                    None => {
                        let h = unsafe { CreateWindowExW(ex_style(edition), l(CLASSE_PERSO).as_ptr(), l("Grand Raid").as_ptr(), WS_POPUP, 0, 0, 1, 1, null_mut(), null_mut(), GetModuleHandleW(null()), null()) };
                        if h.is_null() { self.p.note("fenêtre refusée par Windows"); garde.pop(); continue }
                        self.fens.push(Fen { h, id, demande: d, jeu, toile, anime: Anime::new(id as u32 ^ (id >> 32) as u32, t), place: [0, 0], opacite: 1.0, muet, visible: false, montre: None, pos: (i32::MIN, 0), dernier: 0.0, parlait: -9.0, prise: None })
                    }
                }
            }
            let place = match g.place {
                Some(p) => p,
                None => {
                    let i = self.fens.iter().position(|f| f.id == id).unwrap();
                    let p = self.place_libre(i, &c, &garde);
                    if let Some(g) = self.p.config.lock().gens.get_mut(&k) { g.place = Some(p) }
                    self.p.sauve_bientot();
                    p
                }
            };
            let f = self.fens.iter_mut().find(|f| f.id == id).unwrap();
            let (lg, ht) = (f.jeu.l as i32, f.jeu.h as i32);
            let montree = dans_l_ecran(place, lg, ht);
            if f.prise.is_none() { f.place = montree }
            f.opacite = c.opacite * g.opacite;
            f.muet = muet && c.si_muet != SiMuet::Normal;
        }
        self.fens.retain(|f| garde.contains(&f.id));
    }

    /// Première place libre en bas de l'écran, de gauche à droite.
    fn place_libre(&self, i: usize, c: &crate::config::Config, places: &[u64]) -> [i32; 2] {
        let z = zone_travail();
        let lg = self.fens[i].jeu.l as i32;
        let pris: Vec<(i32, i32)> = self.fens.iter().filter(|f| f.id != self.fens[i].id && places.contains(&f.id)).filter(|f| c.gens.get(&f.id.to_string()).is_some_and(|g| g.place.is_some()) || f.place != [0, 0]).filter(|f| f.place[1] > z.bottom - 60).map(|f| (f.place[0] - f.jeu.l as i32 / 2, f.place[0] + f.jeu.l as i32 / 2)).collect();
        let mut x = z.left + 12;
        while x + lg < z.right { match pris.iter().find(|r| r.0 < x + lg && r.1 > x) { Some(r) => x = r.1 + 6, None => return [x + lg / 2, z.bottom] } }
        [(z.left + 12 + lg / 2 + (i as i32 * 90) % (z.right - z.left - lg).max(1)), z.bottom]
    }

    fn dessine(&mut self, d: &Demande) -> Option<(Jeu, Toile)> {
        if self.source.as_ref().is_none_or(|s| s.0 != d.cle) {
            let dos = crate::config::dossier().join("persos");
            let s = perso::charge(&d.cle, &dos).or_else(|e| { self.p.note(e); perso::charge("evan", &dos) }).ok()?;
            self.source = Some((d.cle.clone(), s));
        }
        let t = d.nom.as_ref().and_then(|n| texte(n, (d.hauteur as i32 * 8 / 100).clamp(13, 44)));
        let jeu = self.source.as_ref()?.1.prepare(d, t.as_ref());
        if !self.edition { self.source = None } // les grands dessins ne restent pas en mémoire
        let toile = Toile::new(jeu.l, jeu.h)?;
        Some((jeu, toile))
    }

    /// Fait avancer tout le monde ; rend l'heure du prochain réveil utile.
    fn avance(&mut self) -> Option<f64> {
        let t = self.p.t();
        let (s, parle_seul) = { let c = self.p.config.lock(); (Style { force: c.animation, clins: c.clins, respire: c.respire, ips: c.ips }, c.afficher == Afficher::Parle) };
        let caches = self.p.caches.load(Relaxed);
        let mut suite: Option<f64> = None;
        let mut tot = |x: Option<f64>| if let Some(x) = x { suite = Some(suite.map_or(x, |s| s.min(x))) };
        let etats: Vec<_> = { let g = self.p.gens.lock(); self.fens.iter().map(|f| g.get(&f.id).map_or((Etat::Silence, voix::Forme::Fermee, 0.0, None), |g| match g.essai.filter(|e| e.1 > t) {
            Some((e, z)) => { let k = ((t * 7.0) as u32).wrapping_mul(2654435761) >> 29; (e, if e != Etat::Parle { voix::Forme::Grande } else { [voix::Forme::Petite, voix::Forme::Grande, voix::Forme::Ronde, voix::Forme::Fermee][k as usize % 4] }, if e == Etat::Parle { 0.25 + k as f32 * 0.1 } else { 1.0 }, Some(z)) }
            None => (g.etat, g.forme, g.ouverture, None),
        })).collect() };
        for (f, (etat, forme, ouv, essai)) in self.fens.iter_mut().zip(etats) {
            if etat != Etat::Silence { f.parlait = t }
            let montrer = !caches && (self.edition || !parle_seul || t - f.parlait < 0.9);
            if !montrer {
                if f.visible { unsafe { ShowWindow(f.h, SW_HIDE); } f.visible = false }
                f.anime.avance(t, Etat::Silence, voix::Forme::Fermee, 0.0, &s);
                continue;
            }
            if parle_seul && !self.edition { tot(Some(f.parlait + 0.91)) }
            tot(essai);
            tot(f.anime.avance(t, etat, forme, ouv, &s));
            let alpha = (f.opacite * 255.0).round().clamp(20.0, 255.0) as u8;
            let voulu = (f.anime.vue as u8, f.muet, alpha);
            let pos = if f.prise.is_some() { f.coin(0.0, 0.0) } else { f.coin(f.anime.dx, f.anime.dy) };
            if f.montre != Some(voulu) { f.peint(voulu.0, voulu.1, self.edition, alpha, pos); f.montre = Some(voulu); f.dernier = t }
            else if pos != f.pos && (t - f.dernier > 0.8 / s.ips as f64 || f.prise.is_some()) {
                unsafe { SetWindowPos(f.h, null_mut(), pos.0, pos.1, 0, 0, SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_NOREDRAW | SWP_NOSENDCHANGING); }
                f.pos = pos;
                f.dernier = t;
            }
            if !f.visible { unsafe { ShowWindow(f.h, SW_SHOWNOACTIVATE); SetWindowPos(f.h, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE); } f.visible = true }
        }
        suite
    }

    fn regle(&self, id: u64, f: impl FnOnce(&mut crate::config::Gens)) { if let Some(g) = self.p.config.lock().gens.get_mut(&id.to_string()) { f(g); g.taille = g.taille.clamp(0.2, 4.0) } self.p.sauve_bientot(); self.p.change() }
    fn edite(&self, oui: bool) { self.p.edition.store(oui, Relaxed); if oui { self.p.caches.store(false, Relaxed) } self.p.change() }
    fn cache(&self) { self.p.caches.fetch_xor(true, Relaxed); self.p.change() }

    fn menu(&self, lignes: &[(usize, &str, bool)], sous: Option<(&str, Vec<(usize, String, bool)>)>) -> usize {
        unsafe {
            let m = CreatePopupMenu();
            for (i, t, c) in lignes { if t.is_empty() { AppendMenuW(m, MF_SEPARATOR, 0, null()); } else { AppendMenuW(m, MF_STRING | if *c { MF_CHECKED } else { 0 }, *i, l(t).as_ptr()); } }
            if let Some((t, v)) = sous { let s = CreatePopupMenu(); for (i, n, c) in v { AppendMenuW(s, MF_STRING | if c { MF_CHECKED } else { 0 }, i, l(&n).as_ptr()); } AppendMenuW(m, MF_POPUP, s as usize, l(t).as_ptr()); }
            SetForegroundWindow(self.maitre);
            let (x, y) = souris();
            let r = TrackPopupMenu(m, TPM_RETURNCMD | TPM_NONOTIFY | TPM_RIGHTBUTTON, x, y, 0, self.maitre, null());
            PostMessageW(self.maitre, WM_NULL, 0, 0);
            DestroyMenu(m);
            r as usize
        }
    }

    fn traite(&mut self, e: Ev) {
        let num = |s: &Self, h: HWND| s.fens.iter().position(|f| f.h == h);
        match e {
            Ev::Prend(h) => if let Some(i) = num(self, h).filter(|_| self.edition) { let (x, y) = souris(); let f = &mut self.fens[i]; f.prise = Some((x - f.place[0], y - f.place[1])) },
            Ev::Glisse(h) => if let Some(i) = num(self, h) { let (x, y) = souris(); let f = &mut self.fens[i]; if let Some((a, b)) = f.prise { f.place = [x - a, y - b] } },
            Ev::Lache(h) => if let Some(i) = num(self, h) { let f = &mut self.fens[i]; if f.prise.take().is_some() { f.place = dans_l_ecran(f.place, f.jeu.l as i32, f.jeu.h as i32); let (id, pl) = (f.id, f.place); self.regle(id, |g| g.place = Some(pl)) } },
            Ev::Molette(h, d) => if let Some(i) = num(self, h).filter(|_| self.edition) { self.regle(self.fens[i].id, |g| g.taille *= 1.07f32.powf(d as f32 / 120.0)) },
            Ev::Double(h) => if let Some(i) = num(self, h).filter(|_| self.edition) { self.regle(self.fens[i].id, |g| g.miroir = !g.miroir) },
            Ev::Menu(h) => if let Some(i) = num(self, h).filter(|_| self.edition) {
                let (id, d) = (self.fens[i].id, self.fens[i].demande.clone());
                let dos = crate::config::dossier().join("persos");
                let mut persos: Vec<(String, String)> = perso::fiches().into_iter().map(|f| (f.cle, f.nom)).collect();
                persos.extend(perso::persos_ajoutes(&dos).into_iter().map(|n| (format!("perso:{n}"), n)));
                let sous = persos.iter().enumerate().map(|(i, p)| (100 + i, p.1.clone(), p.0 == d.cle)).collect();
                let r = self.menu(&[(1, "Plus grand", false), (2, "Plus petit", false), (3, "Retourner", d.miroir), (0, "", false), (4, "En entier", d.cadrage == Cadrage::Entier), (5, "Buste", d.cadrage == Cadrage::Buste), (6, "Tête seule", d.cadrage == Cadrage::Tete), (0, "", false), (7, "Ne plus l'afficher", false), (8, "Verrouiller les persos", false)], Some(("Perso", sous)));
                match r { 1 => self.regle(id, |g| g.taille *= 1.2), 2 => self.regle(id, |g| g.taille /= 1.2), 3 => self.regle(id, |g| g.miroir = !g.miroir), 4 => self.regle(id, |g| g.cadrage = Some(Cadrage::Entier)), 5 => self.regle(id, |g| g.cadrage = Some(Cadrage::Buste)), 6 => self.regle(id, |g| g.cadrage = Some(Cadrage::Tete)), 7 => self.regle(id, |g| g.visible = false), 8 => self.edite(false), n if n >= 100 => if let Some(p) = persos.get(n - 100) { let k = p.0.clone(); self.regle(id, |g| g.perso = Some(k)) }, _ => {} }
            },
            Ev::Icone(m) => match m {
                WM_LBUTTONUP => systeme::ouvre_page(&self.adresse),
                WM_RBUTTONUP => match self.menu(&[(1, "Réglages", false), (2, if self.edition { "Verrouiller les persos" } else { "Placer les persos" }, false), (3, if self.p.caches.load(Relaxed) { "Montrer les persos" } else { "Cacher les persos" }, false), (0, "", false), (4, "Quitter", false)], None) { 1 => systeme::ouvre_page(&self.adresse), 2 => self.edite(!self.edition), 3 => self.cache(), 4 => self.p.fin.store(true, Relaxed), _ => {} },
                _ => {}
            },
            Ev::Touche(1) => self.edite(!self.p.edition.load(Relaxed)),
            Ev::Touche(_) => self.cache(),
            Ev::Ouvre => systeme::ouvre_page(&self.adresse),
            // un jeu vient de passer devant : on repasse au-dessus, une seule fois
            Ev::PremierPlan => for f in self.fens.iter().filter(|f| f.visible) { unsafe { SetWindowPos(f.h, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_NOSENDCHANGING); } },
            Ev::Ecrans => self.rev = 0,
            Ev::IconePerdue => self.icone(NIM_ADD),
            Ev::Fin => self.p.fin.store(true, Relaxed),
        }
    }
}

fn ex_style(edition: bool) -> u32 { WS_EX_LAYERED | WS_EX_TOPMOST | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE | if edition { 0 } else { WS_EX_TRANSPARENT } }
fn style(h: HWND, edition: bool) { unsafe { SetWindowLongPtrW(h, GWL_EXSTYLE, ex_style(edition) as isize); } }

pub fn boucle(p: Arc<Partage>, adresse: String, ouvrir: bool) {
    unsafe {
        if p.config.lock().eco { systeme::eco() }
        let inst = GetModuleHandleW(null());
        let classe = |nom: &[u16], f: WNDPROC| { let mut c: WNDCLASSEXW = std::mem::zeroed(); c.cbSize = size_of::<WNDCLASSEXW>() as u32; c.style = CS_DBLCLKS; c.lpfnWndProc = f; c.hInstance = inst; c.hCursor = LoadCursorW(null_mut(), IDC_SIZEALL); c.lpszClassName = nom.as_ptr(); RegisterClassExW(&c); };
        let (cm, cp) = (l(CLASSE_MAITRE), l(CLASSE_PERSO));
        classe(&cm, Some(proc_maitre));
        classe(&cp, Some(proc_perso));
        BARRE.set(RegisterWindowMessageW(l("TaskbarCreated").as_ptr()));
        let maitre = CreateWindowExW(WS_EX_TOOLWINDOW, cm.as_ptr(), l("Grand Raid Vocal").as_ptr(), WS_POPUP, 0, 0, 0, 0, null_mut(), null_mut(), inst, null());
        let ev = CreateEventW(null(), 0, 0, null());
        let adr = ev as usize;
        p.quand_ca_bouge(move || { SetEvent(adr as HANDLE); });
        let crochet = SetWinEventHook(EVENT_SYSTEM_FOREGROUND, EVENT_SYSTEM_FOREGROUND, null_mut(), Some(premier_plan), 0, 0, WINEVENT_OUTOFCONTEXT | WINEVENT_SKIPOWNPROCESS);
        if crochet.is_null() { p.note("suivi du premier plan impossible") }
        let mut e = Ecran { p: p.clone(), adresse, maitre, fens: vec![], rev: 0, edition: false, touches: Default::default(), source: None, bulle: false };
        e.icone(NIM_ADD);
        if ouvrir { systeme::ouvre_page(&e.adresse) }
        let _ = e.bulle;
        loop {
            let mut m: MSG = std::mem::zeroed();
            while PeekMessageW(&mut m, null_mut(), 0, 0, PM_REMOVE) != 0 { TranslateMessage(&m); DispatchMessageW(&m); }
            for x in EVS.with(|v| std::mem::take(&mut *v.borrow_mut())) { e.traite(x) }
            if p.fin.load(Relaxed) { break }
            let rev = p.rev.load(Relaxed);
            if rev != e.rev { e.rev = rev; e.accorde() }
            let suite = e.avance();
            if EVS.with(|v| !v.borrow().is_empty()) { continue }
            let attente = suite.map_or(INFINITE, |s| ((s - p.t()) * 1000.0).ceil().clamp(1.0, 60000.0) as u32);
            MsgWaitForMultipleObjectsEx(1, &ev, attente, QS_ALLINPUT, MWMO_INPUTAVAILABLE);
        }
        e.icone(NIM_DELETE);
    }
}

//! Les persos à l'écran : une petite fenêtre transparente par perso, toujours au-dessus, que les clics traversent.
//! Rien n'est injecté dans le jeu. Un seul réveil par image pour tout le monde ; il recopie des images déjà prêtes.

use crate::{anime::{Anime, Style}, config::{Afficher, Config, Repos, SiMuet}, film::{Atelier, Film, Tampon}, habit::{Habit, Tenue}, perso::{self, Cadrage, Cle, Jeu}, salon::{Partage, MICRO}, systeme::{self, l}};
use marionnette::joue::{Image, Joue};
use std::{cell::RefCell, ffi::c_void, ptr::{null, null_mut}, sync::{atomic::{AtomicU64, Ordering::Relaxed}, Arc}};
use voix::{Etat, Forme};
use windows_sys::Win32::{Foundation::*, Graphics::Gdi::*, System::{LibraryLoader::GetModuleHandleW, Threading::*}, UI::{Accessibility::{SetWinEventHook, HWINEVENTHOOK}, Input::KeyboardAndMouse::*, Shell::*, WindowsAndMessaging::*}};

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

/// Pseudo dessiné par Windows : blanc, contour noir, prêt à poser.
struct Texte { l: usize, h: usize, px: Vec<u32> }
/// Pseudo gravé sur la plaque d'un cadre : rétréci s'il est trop long, avec un filet clair dessous.
fn gravure(t: &str, [large, haut]: [i32; 2], c: [f32; 3]) -> Option<(usize, usize, Vec<u32>)> {
    let mut px = (haut as f32 * 0.8) as i32;
    let (w, h, v) = loop { let m = lettres(t, px.max(7))?; if m.0 as i32 - 8 <= large || px <= 7 { break m } px = (px as f32 * (large as f32 / (m.0 as f32 - 8.0)).clamp(0.5, 0.94)) as i32 };
    let clair = (c[0] + c[1] + c[2] < 1.5) as u32;
    let px = (0..w * h).map(|i| { let (a, r) = (v[i], if i >= w { v[i - w] * clair * 110 / 255 } else { 0 }); let r = r * (255 - a) / 255; let k = |x: f32| (x * a as f32) as u32 + r; (a + r).min(255) << 24 | k(c[0]).min(255) << 16 | k(c[1]).min(255) << 8 | k(c[2]).min(255) }).collect();
    Some((w, h, px))
}
/// Force de chaque point du texte (0..255)
fn lettres(t: &str, px: i32) -> Option<(usize, usize, Vec<u32>)> {
    unsafe {
        let f = CreateFontW(-px, 0, 0, 0, FW_BOLD as i32, 0, 0, 0, DEFAULT_CHARSET as u32, 0, 0, ANTIALIASED_QUALITY as u32, 0, l("Segoe UI").as_ptr());
        let m: Vec<u16> = t.chars().take(32).collect::<String>().encode_utf16().collect();
        let essai = Toile::new(4, 4)?;
        let a = SelectObject(essai.dc, f);
        let mut s = SIZE { cx: 0, cy: 0 };
        GetTextExtentPoint32W(essai.dc, m.as_ptr(), m.len() as i32, &mut s);
        SelectObject(essai.dc, a);
        let (w, h) = ((s.cx + 8).clamp(8, 900) as usize, (s.cy + 6).clamp(8, 200) as usize);
        let mut c = Toile::new(w, h)?;
        let a = SelectObject(c.dc, f);
        SetTextColor(c.dc, 0xFFFFFF);
        SetBkMode(c.dc, TRANSPARENT as i32);
        TextOutW(c.dc, 4, 3, m.as_ptr(), m.len() as i32);
        GdiFlush();
        SelectObject(c.dc, a);
        DeleteObject(f);
        let v: Vec<u32> = c.px().iter().map(|p| p >> 8 & 255).collect();
        Some((w, h, v))
    }
}
fn texte(t: &str, px: i32) -> Option<Texte> {
    {
        let (w, h, v) = lettres(t, px)?;
        let lit = |x: isize, y: isize| if x >= 0 && y >= 0 && (x as usize) < w && (y as usize) < h { v[y as usize * w + x as usize] } else { 0 };
        let px = (0..h as isize).flat_map(|y| (0..w as isize).map(move |x| (x, y))).map(|(x, y)| {
            let mut o = 0;
            for j in -2isize..=2 { for i in -2isize..=2 { if i * i + j * j <= 5 { o = o.max(lit(x + i, y + j)) } } }
            let b = lit(x, y);
            o << 24 | b << 16 | b << 8 | b
        }).collect();
        Some(Texte { l: w, h, px })
    }
}

/// Ce qu'une fenêtre montre : un perso animé, ou des images PNG.
enum Corps { Film { film: Arc<Film>, joue: Box<Joue>, im: Image }, Png { jeu: Jeu, cle: Cle, anime: Anime } }
impl Corps {
    fn cle(&self) -> &Cle { match self { Corps::Film { film, .. } => &film.cle, Corps::Png { cle, .. } => cle } }
    fn taille(&self) -> (usize, usize) { match self { Corps::Film { film, .. } => (film.l, film.h), Corps::Png { jeu, .. } => (jeu.l, jeu.h) } }
    fn gabarit(&self) -> crate::habit::Gabarit { match self { Corps::Film { film, .. } => film.gabarit(), Corps::Png { jeu, cle, .. } => jeu.gabarit(cle.hauteur) } }
}

#[derive(Clone, PartialEq)]
struct Aspect { miroir: bool, nom: Option<String>, tenue: Tenue }

struct Fen {
    h: HWND, id: u64, corps: Option<Corps>,
    /// la taille ou le perso demandés, et à partir de quand on les prépare (pas à chaque cran de molette)
    voulu: Cle, des: f64, attente: Option<Arc<Film>>,
    /// cadre, flammes, objets autour ; `habit_de` : pour quoi il a été préparé
    habit: Option<Habit>, habit_de: Option<(Cle, Aspect)>, habille: Vec<u32>, hab_tic: u64, voix: (Etat, f32), dec: (f32, f32),
    aspect: Aspect, texte: Option<Texte>, toile: Option<Toile>, ech: f32, feuille: Vec<u32>,
    place: [i32; 2], opacite: f32, muet: bool, visible: bool, sale: bool, montre: Option<(Image, u8)>, pos: (i32, i32), tic: u64, parlait: f64, prise: Option<(i32, i32)>,
}
impl Drop for Fen { fn drop(&mut self) { unsafe { DestroyWindow(self.h); } } }

impl Fen {
    /// Largeur et hauteur du corps à l'écran (sans les bras écartés ni les objets autour)
    fn dims(&self) -> [i32; 2] { if self.corps.is_some() { self.repere().1.map(|v| (v as f32 * self.ech) as i32) } else { [self.voulu.hauteur as i32 * 2 / 3, self.voulu.hauteur as i32] } }
    fn taille(&self) -> (usize, usize) { match (&self.habit, &self.corps) { (Some(h), _) => (h.l, h.h), (_, Some(c)) => c.taille(), _ => (1, 1) } }
    /// Point posé sur l'écran (milieu des pieds, ou du bas du cadre), largeur et hauteur de ce qu'on attrape.
    fn repere(&self) -> ([i32; 2], [i32; 2]) {
        if let Some(h) = &self.habit { return (h.ancre, h.corps) }
        let Some(c) = &self.corps else { return ([0; 2], [1; 2]) };
        let g = c.gabarit();
        ([if self.aspect.miroir { g.l as i32 - g.ancre[0] } else { g.ancre[0] }, g.ancre[1]], g.corps)
    }
    fn coin(&self, dx: f32, dy: f32) -> (i32, i32) {
        let Some(t) = &self.toile else { return (self.place[0], self.place[1]) };
        let ([ax, ay], (cl, ch)) = (self.repere().0, self.taille());
        let marge = (t.l as f32 - cl as f32 * self.ech) / 2.0;
        let ax = ax as f32 * self.ech + marge;
        // le pseudo est sous l'image : on remonte d'autant, et de ce qui dépasse sous les pieds, pour qu'il reste à l'écran
        let bande = self.texte.as_ref().map_or(0, |t| t.h as i32 + ((ch as i32 - ay).max(0) as f32 * self.ech).ceil() as i32);
        let k = self.voulu.hauteur as f32;
        (self.place[0] - ax.round() as i32 + (dx * k).round() as i32, self.place[1] - (ay as f32 * self.ech).round() as i32 - bande + (dy * k).round() as i32)
    }
    /// Recrée la toile quand la taille ou le pseudo changent.
    fn cale(&mut self) -> bool {
        let Some(c) = &self.corps else { return false };
        self.ech = self.voulu.hauteur as f32 / c.cle().hauteur as f32;
        if c.cle().cadrage != self.voulu.cadrage { self.ech = 1.0 }
        let de = (c.cle().clone(), self.aspect.clone());
        if self.habit_de.as_ref() != Some(&de) {
            // pendant qu'on prépare un autre perso ou une autre taille, l'ancien habit reste avec les anciennes images
            let mut g = c.gabarit();
            if self.aspect.miroir { g.ancre[0] = g.l as i32 - g.ancre[0] }
            // un cadre attend des images de perso faites pour lui
            let va = self.aspect.tenue.cadre().is_none() || c.cle().cadre || matches!(c, Corps::Png { .. });
            self.habit = if va { Habit::new(&self.aspect.tenue, g, self.id as u32) } else { None };
            if let (Some(h), Some(n)) = (&mut self.habit, &self.aspect.nom) { h.nom = h.plaque.and_then(|(_, t, c)| gravure(n, t, c)) }
            self.habit_de = Some(de);
        }
        let (cl, ch) = self.taille();
        let (w, h) = ((cl as f32 * self.ech).round().max(1.0) as usize, (ch as f32 * self.ech).round().max(1.0) as usize);
        let grave = self.habit.as_ref().is_some_and(|h| h.nom.is_some());
        self.texte = self.aspect.nom.as_ref().filter(|_| !grave).and_then(|n| texte(n, (self.voulu.hauteur as i32 * 8 / 100).clamp(13, 44)));
        let (tl, th) = self.texte.as_ref().map_or((w, h), |t| (w.max(t.l), h + t.h));
        if self.toile.as_ref().is_none_or(|t| (t.l, t.h) != (tl, th)) { self.toile = Toile::new(tl, th) }
        (self.sale, self.montre) = (true, None);
        self.toile.is_some()
    }
    /// Recopie l'image en cours dans la toile et la donne à Windows.
    fn peint(&mut self, im: Image, tic: u64, edition: bool, alpha: u8, (x, y): (i32, i32), tampon: &mut Tampon, chrono: &[AtomicU64; 3]) {
        let t0 = std::time::Instant::now();
        let (cl, ch) = self.taille();
        let (Some(c), Some(toile)) = (&self.corps, &mut self.toile) else { return };
        let (w, h) = (toile.l, toile.h);
        let (pl, ph) = c.taille();
        let bande = self.texte.as_ref().map_or(0, |t| t.h);
        let direct = w == cl && h == ch + bande;
        // même fenêtre qu'à l'image d'avant : on n'enverra que le rectangle qui a bougé
        let suite = direct && !edition && !self.sale && self.montre.as_ref().is_some_and(|m| m.1 == alpha);
        self.feuille.resize(pl * ph, 0);
        let src = &mut self.feuille[..];
        match c {
            Corps::Film { film, .. } => if !film.compose(&im, self.aspect.miroir, src, tampon) { return },
            Corps::Png { jeu, .. } => { src.copy_from_slice(&jeu.vues[im.scene as usize]); if self.aspect.miroir { for l in src.chunks_exact_mut(pl) { l.reverse() } } }
        }
        if self.muet { for p in src.iter_mut() { if *p != 0 { let a = *p >> 24; let g = (((*p >> 16 & 255) * 77 + (*p >> 8 & 255) * 150 + (*p & 255) * 29) >> 8) * 3 / 4; *p = a << 24 | g << 16 | g << 8 | g } } }
        // cadre, flammes… : même image, habillée
        let mut image = &self.feuille;
        if let Some(a) = &mut self.habit {
            self.habille.resize(cl * ch, 0);
            let tete = match c { Corps::Film { film, .. } => film.tete(&im, self.aspect.miroir), _ => None };
            let n = if self.hab_tic == 0 { 1 } else { tic.saturating_sub(self.hab_tic).min(4) as u32 };
            self.hab_tic = tic;
            a.compose(&self.feuille, n, self.voix.0, self.voix.1, [self.dec.0, self.dec.1].map(|v| v * c.cle().hauteur as f32), tete, &mut self.habille);
            image = &self.habille;
        }
        let d = unsafe { std::slice::from_raw_parts_mut(toile.bits, w * h) };
        let mut bouge = RECT { left: 0, top: 0, right: w as i32, bottom: h as i32 };
        if suite { bouge = crate::film::change(image, d, cl).map_or(RECT { left: 0, top: 0, right: 0, bottom: 0 }, |[x0, y0, x1, y1]| RECT { left: x0 as i32, top: y0 as i32, right: x1 as i32, bottom: y1 as i32 }) }
        else if direct { d[..cl * ch].copy_from_slice(image) }
        else {
            d.fill(0);
            let (dl, dh) = (((cl as f32 * self.ech).round() as usize).min(w), h - bande);
            let (ox, pas) = ((w - dl) / 2, (cl as f32 / dl.max(1) as f32, ch as f32 / dh.max(1) as f32));
            if dl == cl && dh == ch { for y in 0..ch { d[y * w + ox..][..cl].copy_from_slice(&image[y * cl..(y + 1) * cl]) } }
            else {
                // pendant qu'on change la taille : on étire l'image en attendant les vraies
                for y in 0..dh {
                    let v = ((y as f32 + 0.5) * pas.1 - 0.5).clamp(0.0, ch as f32 - 1.0);
                    let (y0, fy) = (v as usize, ((v.fract()) * 256.0) as u32);
                    let (a, b) = (&image[y0 * cl..][..cl], &image[(y0 + 1).min(ch - 1) * cl..][..cl]);
                    for x in 0..dl {
                        let u = ((x as f32 + 0.5) * pas.0 - 0.5).clamp(0.0, cl as f32 - 1.0);
                        let (x0, fx) = (u as usize, (u.fract() * 256.0) as u32);
                        let x1 = (x0 + 1).min(cl - 1);
                        let m = |p: u32, q: u32, f: u32| { let k = |p: u32, q: u32| ((p & 0xFF00FF) * (256 - f) + (q & 0xFF00FF) * f) >> 8 & 0xFF00FF; k(p, q) | k(p >> 8, q >> 8) << 8 };
                        d[y * w + ox + x] = m(m(a[x0], a[x1], fx), m(b[x0], b[x1], fx), fy);
                    }
                }
            }
        }
        if let (Some(t), false) = (&self.texte, suite) { let (y0, ox) = (h - t.h, (w - t.l) / 2); for y in 0..t.h { let l = &mut d[(y0 + y) * w..][..w]; l.fill(0); l[ox..ox + t.l].copy_from_slice(&t.px[y * t.l..(y + 1) * t.l]) } }
        if edition {
            // cadre doré et fond léger : on voit ce qu'on attrape
            for y in 0..h { for x in 0..w {
                let f: u32 = if x < 2 || y < 2 || x + 2 >= w || y + 2 >= h { 0xFFFFC53D } else { 0x2E2E230B };
                let s = d[y * w + x];
                let r = 255 - (s >> 24);
                let m = |k: u32| (s >> k & 255) + (f >> k & 255) * r / 255;
                d[y * w + x] = m(24) << 24 | m(16) << 16 | m(8) << 8 | m(0);
            } }
        }
        let t1 = std::time::Instant::now();
        let b = BLENDFUNCTION { BlendOp: AC_SRC_OVER as u8, BlendFlags: 0, SourceConstantAlpha: alpha, AlphaFormat: AC_SRC_ALPHA as u8 };
        let (ou, taille, zero) = (POINT { x, y }, SIZE { cx: w as i32, cy: h as i32 }, POINT { x: 0, y: 0 });
        if bouge.right > bouge.left || self.pos != (x, y) { unsafe {
            let i = UPDATELAYEREDWINDOWINFO { cbSize: size_of::<UPDATELAYEREDWINDOWINFO>() as u32, hdcDst: null_mut(), pptDst: &ou, psize: &taille, hdcSrc: toile.dc, pptSrc: &zero, crKey: 0, pblend: &b, dwFlags: ULW_ALPHA, prcDirty: if suite && bouge.right > bouge.left { &bouge } else { null() } };
            if UpdateLayeredWindowIndirect(self.h, &i) == 0 { UpdateLayeredWindow(self.h, null_mut(), &ou, &taille, toile.dc, &zero, 0, &b, ULW_ALPHA); }
        } }
        for (c, v) in chrono.iter().zip([1, (t1 - t0).as_nanos() as u64, t1.elapsed().as_nanos() as u64]) { c.fetch_add(v, Relaxed); }
        (self.pos, self.sale, self.montre) = ((x, y), false, Some((im, alpha)));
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

struct Ecran { p: Arc<Partage>, adresse: String, maitre: HWND, fens: Vec<Fen>, rev: u32, edition: bool, touches: (String, String), atelier: Arc<Atelier>, tampon: Tampon }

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
            for f in &mut self.fens { style(f.h, edition); f.sale = true; f.prise = None }
        }
        let gens: Vec<(u64, String, bool)> = self.p.gens.lock().iter().map(|(i, g)| (*i, g.nom.clone(), g.muet)).collect();
        let ecran = unsafe { GetSystemMetrics(SM_CYSCREEN) }.max(480) as f32;
        let mut garde = vec![];
        let moi = self.p.moi();
        for (id, nom, muet) in gens {
            let k = id.to_string();
            let g = c.gens.get(&k).cloned().unwrap_or_default();
            let moi = moi == Some(id) || id == MICRO;
            if !g.visible || (moi && !c.montrer_moi && id != MICRO) || (muet && c.si_muet == SiMuet::Cache && !edition) { continue }
            garde.push(id);
            let hauteur = ((ecran * c.hauteur / 100.0 * g.taille) as u32).clamp(40, 2400);
            let voulu = Cle { perso: g.perso.clone().unwrap_or_else(|| "evan".into()), hauteur, cadrage: g.tenue.cadrage(g.cadrage, c.cadrage), contour: c.contour, cadre: g.tenue.cadre().is_some(), skin: if g.tenue.skin.vide() { Default::default() } else { g.tenue.skin.clone() } };
            let aspect = Aspect { miroir: g.miroir, nom: (c.noms || (c.noms_cadres && g.tenue.cadre().is_some())).then(|| nom.clone()), tenue: g.tenue.sans_skin() };
            let i = match self.fens.iter().position(|f| f.id == id) {
                Some(i) => i,
                None => {
                    let h = unsafe { CreateWindowExW(ex_style(edition), l(CLASSE_PERSO).as_ptr(), l("Grand Raid").as_ptr(), WS_POPUP, 0, 0, 1, 1, null_mut(), null_mut(), GetModuleHandleW(null()), null()) };
                    if h.is_null() { self.p.note("fenêtre refusée par Windows"); garde.pop(); continue }
                    self.fens.push(Fen { h, id, corps: None, voulu: voulu.clone(), des: t, attente: None, habit: None, habit_de: None, habille: vec![], hab_tic: 0, voix: (Etat::Silence, 0.0), dec: (0.0, 0.0), aspect: aspect.clone(), texte: None, toile: None, ech: 1.0, feuille: vec![], place: [0, 0], opacite: 1.0, muet, visible: false, sale: true, montre: None, pos: (i32::MIN, 0), tic: 0, parlait: -9.0, prise: None });
                    self.fens.len() - 1
                }
            };
            let f = &mut self.fens[i];
            if f.voulu != voulu {
                // changer de taille à la molette : on étire tout de suite, et on refait les images quand ça se calme
                let taille = f.corps.is_some() && Cle { hauteur: 0, ..f.voulu.clone() } == Cle { hauteur: 0, ..voulu.clone() };
                (f.voulu, f.attente, f.des) = (voulu, None, if taille { t + 0.5 } else { t });
                f.cale();
            }
            if f.aspect != aspect { f.aspect = aspect; f.cale(); }
            self.avance_film(i, t, &c);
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
            let [lg, ht] = f.dims();
            if f.prise.is_none() { f.place = dans_l_ecran(place, lg, ht) }
            f.opacite = c.opacite * g.opacite;
            let gris = muet && c.si_muet != SiMuet::Normal;
            if f.muet != gris { (f.muet, f.sale) = (gris, true) }
        }
        self.fens.retain(|f| garde.contains(&f.id));
    }

    /// Première place libre en bas de l'écran, de gauche à droite.
    fn place_libre(&self, i: usize, c: &crate::config::Config, places: &[u64]) -> [i32; 2] {
        let z = zone_travail();
        let large = self.fens[i].dims()[0];
        let autres: Vec<(i32, i32)> = self.fens.iter().filter(|f| f.id != self.fens[i].id && places.contains(&f.id)).filter(|f| c.gens.get(&f.id.to_string()).is_some_and(|g| g.place.is_some()) || f.place != [0, 0]).filter(|f| f.place[1] > z.bottom - 60).map(|f| (f.place[0], f.dims()[0])).collect();
        [crate::config::premiere_place(z.left + 12, z.right, large, self.fens.iter().map(|f| f.dims()[0]).sum(), &autres), z.bottom]
    }

    /// Demande les images qu'il faut, et les prend dès qu'elles sont prêtes.
    fn avance_film(&mut self, i: usize, t: f64, c: &Config) {
        let f = &mut self.fens[i];
        if f.corps.as_ref().is_some_and(|c| *c.cle() == f.voulu) {
            if let Some(Corps::Film { film, joue, .. }) = &mut f.corps { joue.repos_seul = !film.complet(); (joue.fait_gestes, joue.cligne) = (c.gestes, c.clins) }
            return;
        }
        if t < f.des { return }
        if let Some(n) = f.voulu.perso.strip_prefix("perso:") {
            match perso::charge_png(&crate::config::dossier().join("persos").join(n), &f.voulu) {
                Ok(jeu) => { f.corps = Some(Corps::Png { jeu, cle: f.voulu.clone(), anime: Anime::new(f.id as u32, t) }); f.cale(); return }
                Err(e) => { self.p.note(e); f.voulu.perso = "evan".into() }
            }
        }
        let film = match &f.attente { Some(a) if a.cle == f.voulu => a.clone(), _ => match self.atelier.film(&f.voulu) { Some(a) => a, None => { f.voulu.perso = "evan".into(); match self.atelier.film(&f.voulu) { Some(a) => a, None => return } } } };
        // même perso à une autre taille : on garde l'ancienne jusqu'à ce que tout soit prêt ; sinon le repos suffit pour commencer
        let meme = f.corps.as_ref().is_some_and(|c| c.cle().perso == f.voulu.perso && c.cle().cadrage == f.voulu.cadrage && c.cle().cadre == f.voulu.cadre);
        if film.complet() || (film.visible() && !meme) {
            let vieux = match f.corps.take() { Some(Corps::Film { joue, im, .. }) if meme && film.complet() => Some((joue, im)), _ => None };
            let (mut joue, im) = vieux.unwrap_or_else(|| (Box::new(Joue::new(film.plan(), f.id as u32 ^ (f.id >> 32) as u32)), Image { scene: 0, i: 0, yeux: 0, bouche: 0, avant: None }));
            joue.repos_seul = !film.complet();
            (joue.fait_gestes, joue.cligne) = (c.gestes, c.clins);
            f.attente = None;
            f.tic = 0;
            f.corps = Some(Corps::Film { film, joue, im });
            f.cale();
        } else { f.attente = Some(film) }
    }

    /// Fait avancer tout le monde ; rend l'heure du prochain réveil utile.
    fn avance(&mut self) -> Option<f64> {
        let t = self.p.t();
        let c = self.p.config.lock().clone();
        let s = Style { force: c.animation, clins: c.clins, respire: c.repos != Repos::Fige, ips: c.ips };
        let parle_seul = c.afficher == Afficher::Parle;
        let caches = self.p.caches.load(Relaxed);
        for i in 0..self.fens.len() { let f = &self.fens[i]; if f.corps.as_ref().is_none_or(|c| *c.cle() != f.voulu) && f.attente.is_none() && t >= f.des { self.avance_film(i, t, &c) } }
        // tout le monde avance au même battement : un seul réveil par image, quel que soit le nombre de persos
        const IPS: f64 = 30.0;
        let tic = (t * IPS + 0.02) as u64;
        let (actif, calme) = (if c.ips < 23 { 2 } else { 1 }, match c.repos { Repos::Fluide if c.ips >= 23 => 1, _ => if c.ips < 23 { 3 } else { 2 } });
        let mut suite: Option<f64> = None;
        let mut tot = |x: Option<f64>| if let Some(x) = x { suite = Some(suite.map_or(x, |s| s.min(x))) };
        let etats: Vec<_> = { let g = self.p.gens.lock(); self.fens.iter().map(|f| g.get(&f.id).map_or((Etat::Silence, Forme::Fermee, 0.0, None), |g| match g.essai.filter(|e| e.1 > t) {
            Some((e, z)) => { let k = ((t * 7.0) as u32).wrapping_mul(2654435761) >> 29; (e, if e != Etat::Parle { Forme::Grande } else { [Forme::Petite, Forme::Entre, Forme::Ronde, Forme::Grande, Forme::Entre][k as usize % 5] }, if e == Etat::Parle { 0.25 + k as f32 * 0.1 } else { 1.0 }, Some(z)) }
            None => (g.etat, g.forme, g.ouverture, None),
        })).collect() };
        let (edition, tampon) = (self.edition, &mut self.tampon);
        for (f, (etat, forme, ouv, essai)) in self.fens.iter_mut().zip(etats) {
            if f.des > t { tot(Some(f.des)) }
            if f.corps.is_none() { continue }
            if etat != Etat::Silence { f.parlait = t }
            let montrer = !caches && (edition || !parle_seul || t - f.parlait < 0.9);
            if !montrer { if f.visible { unsafe { ShowWindow(f.h, SW_HIDE); } f.visible = false } continue }
            if parle_seul && !edition { tot(Some(f.parlait + 0.91)) }
            tot(essai);
            let (mut im, mut dec) = (Image { scene: 0, i: 0, yeux: 0, bouche: 0, avant: None }, (0.0, 0.0));
            f.voix = (etat, ouv);
            match f.corps.as_mut().unwrap() {
                Corps::Film { joue, im: derniere, .. } => {
                    let bouge = etat != Etat::Silence || !joue.au_repos();
                    if !bouge && (c.repos == Repos::Fige || f.muet) {
                        let (i, s) = joue.fige(t);
                        (*derniere, f.tic) = (i, tic);
                        tot(s);
                    } else {
                        let pas = if bouge { actif } else { calme };
                        if tic / pas != f.tic / pas || f.montre.is_none() {
                            // autant d'images que de temps passé : jamais de ralenti si Windows nous réveille en retard
                            let n = if f.tic == 0 { 1 } else { tic.saturating_sub(f.tic).clamp(1, 4) };
                            for _ in 0..n { *derniere = joue.suite(t, etat, forme) }
                            f.tic = tic;
                        } else if let Some(b) = joue.bouche_de_suite(etat, forme) { derniere.bouche = b } // la voix vient de changer : pas question d'attendre l'image suivante
                        tot(Some(((tic / pas + 1) * pas) as f64 / IPS));
                    }
                    im = *derniere;
                }
                Corps::Png { anime, .. } => { tot(anime.avance(t, etat, forme, ouv, &s)); im.scene = anime.vue as u8; dec = (anime.dx, anime.dy) }
            }
            let alpha = (f.opacite * 255.0).round().clamp(20.0, 255.0) as u8;
            // le feu, les objets et la lumière du cadre bougent même quand le perso ne change pas ; un micro coupé les calme
            let pas = if etat != Etat::Silence { actif } else { calme };
            let vit = f.habit.as_ref().is_some_and(|h| h.vit() || etat != Etat::Silence) && !(etat == Etat::Silence && (c.repos == Repos::Fige || f.muet));
            let anime = vit && tic / pas != f.hab_tic / pas;
            if vit { tot(Some(((tic / pas + 1) * pas) as f64 / IPS)) }
            // dans un cadre, c'est le perso qui bondit, pas le cadre
            f.dec = if f.habit.is_some() { std::mem::take(&mut dec) } else { (0.0, 0.0) };
            let pos = if f.prise.is_some() { f.coin(0.0, 0.0) } else { f.coin(dec.0, dec.1) };
            if anime || f.sale || f.montre != Some((im, alpha)) { f.peint(im, tic, edition, alpha, pos, tampon, &self.p.chrono) }
            else if pos != f.pos {
                unsafe { SetWindowPos(f.h, null_mut(), pos.0, pos.1, 0, 0, SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_NOREDRAW | SWP_NOSENDCHANGING); }
                f.pos = pos;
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
            Ev::Prend(h) => if let Some(i) = num(self, h).filter(|_| self.edition) { 
                // celui qu'on attrape passe devant les autres (et y reste : le dernier de la liste est devant)
                let (x, y) = souris(); let mut f = self.fens.remove(i); f.prise = Some((x - f.place[0], y - f.place[1]));
                unsafe { SetWindowPos(f.h, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE); }
                self.fens.push(f)
            },
            Ev::Glisse(h) => if let Some(i) = num(self, h) { let (x, y) = souris(); let f = &mut self.fens[i]; if let Some((a, b)) = f.prise { f.place = [x - a, y - b] } },
            Ev::Lache(h) => if let Some(i) = num(self, h) { let f = &mut self.fens[i]; if f.prise.take().is_some() { let d = f.dims(); f.place = dans_l_ecran(f.place, d[0], d[1]); let (id, pl) = (f.id, f.place); self.regle(id, |g| g.place = Some(pl)) } },
            Ev::Molette(h, d) => if let Some(i) = num(self, h).filter(|_| self.edition) { self.regle(self.fens[i].id, |g| g.taille *= 1.07f32.powf(d as f32 / 120.0)) },
            Ev::Double(h) => if let Some(i) = num(self, h).filter(|_| self.edition) { self.regle(self.fens[i].id, |g| g.miroir = !g.miroir) },
            Ev::Menu(h) => if let Some(i) = num(self, h).filter(|_| self.edition) {
                let (id, d, miroir) = (self.fens[i].id, self.fens[i].voulu.clone(), self.fens[i].aspect.miroir);
                let persos = perso::tous(&crate::config::dossier().join("persos"));
                let sous = persos.iter().enumerate().map(|(i, p)| (100 + i, p.1.clone(), p.0 == d.perso)).collect();
                let r = self.menu(&[(1, "Plus grand", false), (2, "Plus petit", false), (3, "Retourner", miroir), (0, "", false), (4, "En entier", d.cadrage == Cadrage::Entier), (5, "Buste", d.cadrage == Cadrage::Buste), (6, "Tête seule", d.cadrage == Cadrage::Tete), (0, "", false), (7, "Ne plus l'afficher", false), (8, "Verrouiller les persos", false)], Some(("Perso", sous)));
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
        let q = p.clone();
        let atelier = Atelier::new(crate::config::dossier().join("cache"), systeme::fil_discret, move |e| { if let Some(e) = e { q.note(e) } q.change() });
        let mut e = Ecran { p: p.clone(), adresse, maitre, fens: vec![], rev: 0, edition: false, touches: Default::default(), atelier, tampon: Default::default() };
        // minuterie précise (Windows 10 et plus) : des mouvements réguliers sans accélérer l'horloge de tout le PC
        let precis = CreateWaitableTimerExW(null(), null(), CREATE_WAITABLE_TIMER_HIGH_RESOLUTION, TIMER_ALL_ACCESS);
        e.icone(NIM_ADD);
        if ouvrir { systeme::ouvre_page(&e.adresse) }
        loop {
            let mut m: MSG = std::mem::zeroed();
            while PeekMessageW(&mut m, null_mut(), 0, 0, PM_REMOVE) != 0 { TranslateMessage(&m); DispatchMessageW(&m); }
            for x in EVS.with(|v| std::mem::take(&mut *v.borrow_mut())) { e.traite(x) }
            if p.fin.load(Relaxed) { break }
            let rev = p.rev.load(Relaxed);
            if rev != e.rev { e.rev = rev; e.accorde() }
            let suite = e.avance();
            if EVS.with(|v| !v.borrow().is_empty()) { continue }
            let reste = suite.map(|s| (s - p.t()).clamp(0.0005, 60.0));
            let cible = reste.map_or(0, |s| -(s * 1e7) as i64);
            if !precis.is_null() && reste.is_some() && SetWaitableTimer(precis, &cible, 0, None, null(), 0) != 0 { MsgWaitForMultipleObjectsEx(2, [ev, precis].as_ptr(), 1000, QS_ALLINPUT, MWMO_INPUTAVAILABLE); }
            else { MsgWaitForMultipleObjectsEx(1, &ev, reste.map_or(INFINITE, |s| (s * 1000.0).ceil() as u32), QS_ALLINPUT, MWMO_INPUTAVAILABLE); }
        }
        e.icone(NIM_DELETE);
    }
}

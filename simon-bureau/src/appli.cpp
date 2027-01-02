#include "appli.h"
#include "panneau.h"
#include <windowsx.h>
#include <dwmapi.h>
#include <shellapi.h>
#include <shobjidl.h>
#include <shlobj.h>
#include <cstring>
Appli* A_ = nullptr;
double maintenant() { static LARGE_INTEGER f = [] { LARGE_INTEGER q; QueryPerformanceFrequency(&q); return q; }(); LARGE_INTEGER t; QueryPerformanceCounter(&t); return (double)t.QuadPart / (double)f.QuadPart; }
std::pair<const uint8_t*, size_t> ressource(int id) { HRSRC r = FindResourceW(nullptr, MAKEINTRESOURCEW(id), (LPCWSTR)RT_RCDATA); if (!r) return { nullptr, 0 }; return { (const uint8_t*)LockResource(LoadResource(nullptr, r)), SizeofResource(nullptr, r) }; }
std::wstring Appli::nomDe(const std::wstring& c) { size_t a = c.find_last_of(L"\\/"), b = c.find_last_of(L'.'); a = a == c.npos ? 0 : a + 1; return c.substr(a, b == c.npos || b < a ? c.npos : b - a); }
std::wstring Appli::large(const std::string& s) { int n = MultiByteToWideChar(CP_UTF8, 0, s.data(), (int)s.size(), nullptr, 0); std::wstring w(n, 0); MultiByteToWideChar(CP_UTF8, 0, s.data(), (int)s.size(), w.data(), n); return w; }
static UINT dpiEn(double x, double y) { HMONITOR m = MonitorFromPoint({ (LONG)x, (LONG)y }, MONITOR_DEFAULTTONEAREST); static auto f = (HRESULT(WINAPI*)(HMONITOR, int, UINT*, UINT*))(void*)GetProcAddress(LoadLibraryW(L"shcore.dll"), "GetDpiForMonitor"); UINT a = 96, b = 96; if (f) f(m, 0, &a, &b); return a ? a : 96; }
static RECT travailEn(double x, double y) { MONITORINFO m = { sizeof m, {}, {}, 0 }; GetMonitorInfoW(MonitorFromPoint({ (LONG)x, (LONG)y }, MONITOR_DEFAULTTONEAREST), &m); return m.rcWork; }
float Appli::unite(const Simon& q) const { return 24 * r.ou[r.place].taille / 100 * dpiEn(q.x, q.y) / 96; }

const wchar_t* const PERSO[PERSOS] = { L"Simon", L"Militaire", L"Lun", L"Usayuko", L"Ashura", L"Miles", L"Tirlot", L"Lysia", L"Frigy" };

// ── la carte graphique et les peluches
bool Appli::carte() {
  for (auto& q : s) for (int i = 0; i < ANNEAU; i++) { q.toile.relit[i].Reset(); q.toile.plein[i] = false; q.toile.n = 0; } if (!rendu.ouvre(essai > 1)) return false;
  for (int& h : habits) h = -1; for (int i = 0; i < r.combien; i++) if (!peluche(r.habit[i])) return false;
  return true;
}
bool Appli::peluche(int k) { // une peluche n'arrive en mémoire que le jour où elle danse
  if (habits[k] >= 0) return true; auto q = ressource(R_PERSO0 + k); if (!q.first || !mod[k].lit(q.first, q.second)) return false; habits[k] = rendu.habille(mod[k], q.first + q.second - 640 * 480 * 4); mod[k].sommets = {}; mod[k].faces = {}; return habits[k] >= 0; // la carte a tout : on ne garde que le squelette
}
const uint8_t* Appli::portrait(int h) const { auto q = ressource(R_PORTRAITS); return q.second >= (size_t)(h + 1) * 128 * 128 * 4 ? q.first + h * 128 * 128 * 4 : nullptr; } // sa tête, 128 × 128, dessinée d'avance (outils/portraits.py)

// ── les fenêtres : une par Simon, transparentes, sans bordure
void Appli::ferme(Simon& q) { if (q.h) { HWND h = q.h; q.h = nullptr; DestroyWindow(h); } if (q.dc) { SelectObject(q.dc, q.vieux); DeleteObject(q.dib); DeleteDC(q.dc); q.dc = nullptr; q.pix = nullptr; q.L = q.H = 0; } q.toile = {}; q.visible = false; q.pris = q.appui = false; }
bool Appli::trouveFond() { // la place entre le fond d'écran et les icônes, telle que Windows la cache
  HWND p = FindWindowW(L"Progman", nullptr); fondH = nullptr; if (!p) return false; DWORD_PTR x; SendMessageTimeoutW(p, 0x052C, 0xD, 1, SMTO_NORMAL, 600, &x);
  if (HWND v = FindWindowExW(p, nullptr, L"SHELLDLL_DefView", nullptr); v && (GetWindowLongW(p, GWL_EXSTYLE) & 0x00200000)) { fondH = p; return true; } // Windows 11 récent : tout vit dans Progman
  struct W { HWND o; } w = { nullptr }; EnumWindows([](HWND h, LPARAM l) -> BOOL { if (FindWindowExW(h, nullptr, L"SHELLDLL_DefView", nullptr)) if (HWND q = FindWindowExW(nullptr, h, L"WorkerW", nullptr)) ((W*)l)->o = q; return TRUE; }, (LPARAM)&w); fondH = w.o ? w.o : p; return true;
}
void Appli::fenetres() {
  int ou = lieu(); bool voir = !cachee && !plein && !session; HWND bureau = nullptr; if (ou == BUREAU) { struct W { HWND o; } w = { nullptr }; EnumWindows([](HWND h, LPARAM l) -> BOOL { if (!FindWindowExW(h, nullptr, L"SHELLDLL_DefView", nullptr)) return TRUE; ((W*)l)->o = h; return FALSE; }, (LPARAM)&w); bureau = w.o; }
  for (auto& q : s) {
    if (q.i >= r.combien) { ferme(q); continue; } if (q.h && !IsWindow(q.h)) { q.h = nullptr; ferme(q); }
    if (!q.h) { q.garde = {}; DWORD ex = WS_EX_LAYERED | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE | (r.traverse && !bouge ? WS_EX_TRANSPARENT : 0) | (ou == DEVANT ? WS_EX_TOPMOST : 0);
      if (ou == FOND && trouveFond()) { q.h = CreateWindowExW(WS_EX_LAYERED | WS_EX_NOACTIVATE | WS_EX_TRANSPARENT, L"SimonPeluche", L"Simon", WS_POPUP, 0, 0, 1, 1, nullptr, nullptr, inst, &q); if (q.h) { SetWindowLongPtrW(q.h, GWL_STYLE, WS_CHILD); SetParent(q.h, fondH); HWND v = FindWindowExW(fondH, nullptr, L"SHELLDLL_DefView", nullptr); SetWindowPos(q.h, v ? v : HWND_TOP, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE); } }
      else q.h = CreateWindowExW(ex, L"SimonPeluche", L"Simon", WS_POPUP, 0, 0, 1, 1, ou == BUREAU ? bureau : nullptr, nullptr, inst, &q); // au bureau : attaché à lui, il reste visible avec « Afficher le bureau »
      if (!q.h) continue; if (ou != FOND) { DragAcceptFiles(q.h, TRUE); if (ou == BUREAU) { HWND av = bureau ? GetWindow(bureau, GW_HWNDPREV) : nullptr; while (av == q.h && av) av = GetWindow(av, GW_HWNDPREV); SetWindowPos(q.h, !bureau ? HWND_BOTTOM : av ? av : HWND_TOP, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_NOOWNERZORDER); } } int& h = r.habit[q.i]; if (!peluche(h)) h = 0; if (q.corps.mod != &mod[h]) q.corps.prend(mod[h]); q.toile.n = 0; q.visible = false; rang[0] = -1; }
    if (!voir && q.visible) { ShowWindow(q.h, SW_HIDE); q.visible = false; q.toile.n = 0; } }
  if (pan) pan->devant(); // un Simon de plus ne doit pas cacher les réglages
}
void Appli::toile(Simon& q) {
  float u = unite(q) * 1.13f, cote = 8.75f; for (int i = 0; i < r.combien; i++) if (s[i].corps.mod) cote = std::max(cote, s[i].corps.mod->cote); int L = ((int)(2 * cote * u) + 31) / 16 * 16, H = ((int)(17.6f * u) + 31) / 16 * 16; if (q.dc && q.L == L && q.H == H) return; if (q.dc) { SelectObject(q.dc, q.vieux); DeleteObject(q.dib); DeleteDC(q.dc); } BITMAPINFO b = {}; b.bmiHeader = { sizeof(BITMAPINFOHEADER), L, -H, 1, 32, BI_RGB, 0, 0, 0, 0, 0 }; q.dc = CreateCompatibleDC(nullptr); q.dib = CreateDIBSection(q.dc, &b, DIB_RGB_COLORS, (void**)&q.pix, nullptr, 0); q.vieux = SelectObject(q.dc, q.dib); q.L = L; q.H = H; q.peint = q.garde = {}; q.toile.n = 0;
}
void Appli::dessine(Simon& q, float dt) {
  toile(q); if (!q.pix) return; float u = unite(q); Instant in; double t = ta - base; bool tient = q.pris; if (danse && d) in = d->a(d->role(q.i, r.combien), t); else in.pose = assise(vie + q.i * 1.7);
  q.plan = in.plan; q.fondu = std::min(1.f, q.fondu + dt / q.duree); Pose p = q.fondu < 1 ? fond(q.depuis, in.pose, doux(q.fondu)) : in.pose; q.derniere = p; q.tenu += ((tient ? 1.f : 0.f) - q.tenu) * (1 - std::exp(-dt * (tient ? 16 : 9))); if (q.tenu < .002f && !tient) q.tenu = 0;
  // dans la main : elle se balance avec le mouvement, et s'écrase un peu quand on la repose
  V3 pousse; if (dt > 0) { double nvx = (q.x - q.lx) / dt / u, nvy = (q.y - q.ly) / dt / u; q.lx = q.x; q.ly = q.y; if (q.tenu > 0 || tient) { double kx = 1 - std::exp(-dt * 20), ax, ay, ovx = q.vx, ovy = q.vy; q.vx += (nvx - q.vx) * kx; q.vy += (nvy - q.vy) * kx; ax = (q.vx - ovx) / dt; ay = (q.vy - ovy) / dt; pousse = { lim((float)-ax, -520, 520) * q.tenu, lim((float)ay, -520, 520) * q.tenu, 0 }; float but = lim((float)(q.vx * -.011), -.75f, .75f); int n = std::max(1, (int)std::ceil(dt * 240)); float h = dt / n; for (int i = 0; i < n; i++) { q.pencheV += ((but - q.penche) * 95 - q.pencheV * 4.5f) * h; q.penche += q.pencheV * h; } } else { q.vx = q.vy = 0; q.penche *= std::exp(-dt * 10); q.pencheV = 0; } int n = std::max(1, (int)std::ceil(dt * 240)); float h = dt / n; for (int i = 0; i < n; i++) { q.ecraseV += (-q.ecrase * 420 - q.ecraseV * 11) * h; q.ecrase += q.ecraseV * h; } }
  if (q.tenu > 0) { p = fond(p, portee(vie), doux(q.tenu)); p.v[BZ] += q.penche * q.tenu; p.v[HX] *= 1 - q.tenu; } q.corps.mollesse = q.tenu; q.corps.resout(p, dt, pousse);
  float av = lim(in.devant) * (1 - q.tenu) * (r.combien > 1), e = u * (1 + .12f * av); double wx = q.x + p.v[HX] * e, wy = q.y + .55 * u * av; if (r.combien > 1 && r.ensemble) { double c = 0; for (int i = 0; i < r.combien; i++) c += s[i].x / r.combien; wx += (c - q.x) * .10 * av; } q.ech = e;
  Plan k; k.L = q.L; k.H = q.H; k.s = e; double bx = q.L / 2, by = q.H - std::ceil(1.5 * e), fx = std::floor(wx - bx - 4 * e * std::sin(q.penche * q.tenu)), fy = std::floor(wy - by + 2.6 * e * q.tenu); k.cx = (float)(wx - fx); k.cy = (float)(wy - fy); k.x = -p.v[HX]; k.ecrase = lim(q.ecrase, -.12f, .2f); k.ombre = r.ombre ? 1 - q.tenu : 0; k.sol = 1 - q.tenu; q.orig[q.toile.n % ANNEAU] = { (LONG)fx, (LONG)fy }; rendu.dessine(q.corps, habits[r.habit[q.i]], k, q.toile);
}
void Appli::pose(Simon& q, bool tout) { // l'image sort de la carte et se pose sur le bureau
  const uint8_t* px; int pas; Cadre c; if (!q.h || !q.pix) return; if (q.toile.n < 2) tout = true; int i = q.toile.n - (tout ? 1 : 2); if (i < 0 || !rendu.lit(q.toile, tout, px, pas, c)) return; POINT o = q.orig[i % ANNEAU]; const Cadre v = q.peint;
  for (int y = v.y; y < v.y + v.h; y++) { uint8_t* l = q.pix + (size_t)(y * q.L) * 4; if (y < c.y || y >= c.y + c.h) memset(l + v.x * 4, 0, v.l * 4); else { if (v.x < c.x) memset(l + v.x * 4, 0, std::min(v.l, c.x - v.x) * 4); int a = std::max(v.x, c.x + c.l), b = v.x + v.l; if (b > a) memset(l + a * 4, 0, (b - a) * 4); } } // on efface ce que l'image d'avant laissait dépasser
  if (essai && (c.x <= 0 || c.y <= 0 || c.x + c.l >= q.L || c.y + c.h >= q.H)) nBord++;
  for (int y = 0; y < c.h; y++) memcpy(q.pix + ((size_t)(y + c.y) * q.L + c.x) * 4, px + (size_t)y * pas, (size_t)c.l * 4); rendu.rend(q.toile); q.peint = c;
  // la fenêtre garde sa taille tant que possible : en changer coûte cher à Windows
  Cadre& g = q.garde; double n = maintenant(); int x0 = c.x & ~15, y0 = c.y & ~15, x1 = std::min(q.L, (c.x + c.l + 15) & ~15), y1 = std::min(q.H, (c.y + c.h + 15) & ~15); if (g.vide() || n - q.gardeT > 4) { g = { x0, y0, x1 - x0, y1 - y0 }; q.gardeT = n; } else { int a = std::min(g.x, x0), b = std::min(g.y, y0), e = std::max(g.x + g.l, x1), f = std::max(g.y + g.h, y1); g = { a, b, e - a, f - b }; }
  POINT w = { o.x + g.x, o.y + g.y }, sr = { g.x, g.y }; SIZE t = { g.l, g.h }; BLENDFUNCTION f = { AC_SRC_OVER, 0, 255, AC_SRC_ALPHA }; bool enfant = lieu() == FOND && fondH; if (enfant) { ScreenToClient(fondH, &w); SetWindowPos(q.h, nullptr, w.x, w.y, t.cx, t.cy, SWP_NOZORDER | SWP_NOACTIVATE | SWP_NOREDRAW | SWP_NOOWNERZORDER | SWP_NOSENDCHANGING); } UpdateLayeredWindow(q.h, nullptr, enfant ? nullptr : &w, &t, q.dc, &sr, 0, &f, ULW_ALPHA); if (!q.visible) { ShowWindow(q.h, SW_SHOWNOACTIVATE); q.visible = true; }
}

void Appli::ordonne() { // deux danseurs qui se croisent : celui de devant cache l'autre
  if (pan) pan->garde(); // les réglages restent au-dessus
  int n = r.combien, o[3]; if (n < 2) return; bool neuf = rang[0] < 0; for (int i = 0; i < 3; i++) o[i] = neuf ? 2 - i : rang[i]; // la dernière fenêtre ouverte est au-dessus
  for (int p = 0; p < 2; p++) for (int i = 0; i < 2; i++) { int a = o[i], b = o[i + 1]; if ((a >= n && b < n) || (a < n && b < n && danse && s[b].plan > s[a].plan + .3f)) std::swap(o[i], o[i + 1]); }
  if (!neuf && !memcmp(o, rang, sizeof rang)) return; for (int i = 1; i < n; i++) if (s[o[i]].h && s[o[i - 1]].h) SetWindowPos(s[o[i]].h, s[o[i - 1]].h, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_NOOWNERZORDER | SWP_NOSENDCHANGING); memcpy(rang, o, sizeof rang);
}

// ── le temps : la danse suit la musique, et la musique seulement
double Appli::facteur() const { Musique m = son.musique(); if (!d || !m || (m->deLaDanse && !r.allure)) return 1; double f = m->deLaDanse ? 1 : std::pow(2., std::round(std::log2(d->bpm / std::max(30.f, m->bpm)))); return f * std::pow(2., r.allure); } // une musique deux fois plus rapide se danse un temps sur deux
float Appli::bpm() const { Musique m = son.musique(); return m ? m->bpm : 0; }
void Appli::image(double dt) {
  if (enImage) return; enImage = true; double tm = std::min(dt, .1); vie += tm;
  if (danse && d) { Musique m = son.musique(); double k = facteur(), b, v = (m ? m->bpm : d->bpm) / 60 * k; ta += dt * v; if (son.battement(b)) { double c = b * k, e = c - ta; if (std::fabs(e) > .6) { base += std::round(e / 4) * 4 * (m && !m->deLaDanse); ta = c; for (auto& q : s) { q.depuis = q.derniere; q.fondu = 0; q.duree = .25f; } } else ta += e * (1 - std::exp(-dt * 5)); } if (m && m->deLaDanse && r.allure == 0) base = 0; if (toutes && ta - base >= (d->total() * 60 / d->bpm < 13 ? d->total() + d->temps : d->total()) - .02) suivante(); }
  double m0 = essai ? maintenant() : 0; for (int i = 0; i < r.combien; i++) if (s[i].h) dessine(s[i], (float)tm); rendu.pousse(); double m1 = essai ? maintenant() : 0; bool tout = !danse; for (int i = 0; i < r.combien; i++) if (s[i].pris) tout = true; for (int i = 0; i < r.combien; i++) if (s[i].h) pose(s[i], tout); ordonne(); nImages++; if (essai) { tDessin += m1 - m0; tPose += maintenant() - m1; }
  if (rendu.perdu()) { for (auto& q : s) q.toile = {}; if (!carte()) perduT = maintenant(); } enImage = false;
}
bool Appli::repos() const { for (int i = 0; i < r.combien; i++) { const Simon& q = s[i]; if (q.pris || q.tenu > 0 || q.fondu < 1 || std::fabs(q.ecrase) + std::fabs(q.ecraseV) * .05f > .003f || q.toile.n < 2) return false; } return !danse; }
double Appli::cadence() const { if (cachee || plein || session || !ecran || !rendu.vivant()) return 0; bool tient = false; for (auto& q : s) tient |= q.pris; if (couvert && !tient) return 1; bool eco = !secteur && r.batterie; double c = repos() ? (eco ? 12 : 20) : eco && !tient ? 30 : r.cadence ? r.cadence : 60; return rendu.logiciel() ? std::min(c, 30.) : c; }
void Appli::prochaine(double c) { // l'image suivante, calée sur le rythme de l'écran
  double n = maintenant(); if (n - vsyncT > 1) { vsyncT = n; DWM_TIMING_INFO t = {}; t.cbSize = sizeof t; static double f = [] { LARGE_INTEGER q; QueryPerformanceFrequency(&q); return (double)q.QuadPart; }(); if (SUCCEEDED(DwmGetCompositionTimingInfo(nullptr, &t)) && t.qpcRefreshPeriod > f / 1000 && t.qpcRefreshPeriod < f / 20) { periode = (double)t.qpcRefreshPeriod / f; vsync = (double)t.qpcVBlank / f; } else { periode = 1 / 60.; vsync = 0; } }
  double k = std::max(1., std::round(1 / (c * periode))), pas = k * periode, v = reveil + pas; if (v < n + .0005) v = n + .0005; double q = std::ceil((v - vsync - periode * .2) / periode - .25); v = vsync + periode * (q + .2); while (v < n + .0003) v += periode; reveil = v;
}

// ── la danse et la musique
void Appli::fixe(const Danse* q) { d = q; base = std::floor(ta + .5); for (auto& p : s) { p.depuis = p.derniere; p.fondu = 0; p.duree = .45f; } }
void Appli::musique() {
  if (!r.musique.empty()) { if (mienne && mienne->chemin == r.musique) { if (son.musique() != mienne) { son.joue(mienne); ta = base = 0; } } return; }
  size_t i = d ? d - danses.data() : 0; auto q = ressource(R_SON0 + (int)i); Musique m; if (q.first) { bool court = d->cle == "cavalier"; m = ouvreIntegree(q.first, q.second, large(d->nom).c_str(), d->bpm, d->debut, court ? 0 : d->reprise, court ? 40 : d->total()); if (m) m->deLaDanse = true; }
  if (!m) { Musique a = son.musique(); if (a && a->chemin == L"*") m = a; else if (q = ressource(R_SON_DEFAUT); q.first) { m = ouvreIntegree(q.first, q.second, L"La musique de Simon", 131.99, 0, 0, 32); if (m) m->chemin = L"*"; } } if (m && m != son.musique()) { son.joue(m); ta = base = 0; }
}
void Appli::choisitDanse(const std::wstring& cle) {
  const Danse* q = nullptr; toutes = cle == L"*"; for (auto& x : danses) if (large(x.cle) == cle) q = &x; if (!q) q = toutes && d ? d : &danses[0]; r.danse = cle; bool autre = q != d; if (autre || !danse) fixe(q); if (autre || !son.musique()) musique(); if (!danse) danser(true); change(); if (pan) pan->rafraichit();
}
void Appli::suivante() { size_t i = d - danses.data(); fixe(&danses[(i + 1) % danses.size()]); musique(); if (pan) pan->rafraichit(); }
void Appli::danser(bool oui) { if (oui == danse) return; danse = oui; if (oui && !son.musique()) musique(); son.pause(!oui || cachee || plein || session); for (auto& q : s) { q.depuis = q.derniere; q.fondu = 0; q.duree = oui ? .45f : .7f; } reveil = 0; if (pan) pan->rafraichit(); }
void Appli::allure(int a) { double av = facteur(); r.allure = a; double k = facteur() / av, t = ta - base; ta *= k; base = ta - t; for (auto& q : s) { q.depuis = q.derniere; q.fondu = 0; q.duree = .3f; } change(); }
void Appli::volume(int v, bool muet) { r.volume = v; r.muet = muet; son.volume(muet ? 0 : v / 100.f); change(); }
void Appli::arrete() { arret = true; if (fil.joinable()) fil.join(); arret = false; travail = false; }
void Appli::choisitMusique(const std::wstring& c) {
  arrete(); erreur.clear(); r.musique = c; change(); if (c.empty()) { musique(); base = 0; for (auto& q : s) { q.depuis = q.derniere; q.fondu = 0; } if (!danse) danser(true); return; } if (mienne && mienne->chemin == c) { musique(); if (!danse) danser(true); return; }
  travail = true; avance = 0; fil = std::thread([this, c, h = maitre] { CoInitializeEx(nullptr, COINIT_MULTITHREADED); SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_BELOW_NORMAL); std::wstring e; Musique m = ouvreFichier(c, e, arret, avance); CoUninitialize(); if (arret) return; PostMessageW(h, M_PRET, (WPARAM)(m ? nullptr : new std::wstring(e)), (LPARAM)(m ? new Musique(m) : nullptr)); });
}
void Appli::ajoute(const std::wstring& c) { for (size_t i = 0; i < r.miennes.size(); i++) if (!_wcsicmp(r.miennes[i].c_str(), c.c_str())) { r.miennes.erase(r.miennes.begin() + i); break; } r.miennes.insert(r.miennes.begin(), c); if (r.miennes.size() > 12) r.miennes.resize(12); choisitMusique(c); }
void Appli::oublie(size_t i) { if (i >= r.miennes.size()) return; bool c = r.miennes[i] == r.musique; r.miennes.erase(r.miennes.begin() + i); change(); if (c) choisitMusique(L""); }
void Appli::importe() { // la fenêtre « Ouvrir » de Windows, dans son propre fil : Simon continue de danser
  if (dialogue.exchange(true)) return; std::thread([this, h = maitre] { CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED); { Com<IFileOpenDialog> f; std::wstring* o = nullptr; if (SUCCEEDED(CoCreateInstance(CLSID_FileOpenDialog, nullptr, CLSCTX_INPROC_SERVER, __uuidof(IFileOpenDialog), (void**)f.GetAddressOf()))) { COMDLG_FILTERSPEC t[] = { { L"Musiques et vidéos", L"*.mp3;*.wav;*.ogg;*.flac;*.m4a;*.aac;*.wma;*.mp4;*.m4v;*.mov;*.webm;*.mkv" }, { L"Tous les fichiers", L"*.*" } }; f->SetFileTypes(2, t); f->SetTitle(L"Choisir une musique pour Simon"); Com<IShellItem> i; PWSTR p; if (SUCCEEDED(f->Show(nullptr)) && SUCCEEDED(f->GetResult(&i)) && SUCCEEDED(i->GetDisplayName(SIGDN_FILESYSPATH, &p))) { o = new std::wstring(p); CoTaskMemFree(p); } } PostMessageW(h, M_FICHIER, 0, (LPARAM)o); } CoUninitialize(); dialogue = false; }).detach();
}

// ── combien, où, comment
void Appli::range(double cx, double y) { float u = unite(s[0]); double e = 9.6 * u; static const double X[4][3] = { {}, { 0, 0, 0 }, { -.5, .5, 0 }, { 0, -1, 1 } }; for (int i = 0; i < r.combien; i++) { s[i].x = s[i].lx = cx + X[r.combien][i] * e; s[i].y = s[i].ly = y; } RECT w = travailEn(cx, y); double a = 1e9, b = -1e9; for (int i = 0; i < r.combien; i++) { a = std::min(a, s[i].x); b = std::max(b, s[i].x); } double m = 4.6 * u, dx = a - m < w.left ? w.left - a + m : b + m > w.right ? w.right - b - m : 0; for (int i = 0; i < r.combien; i++) s[i].x = s[i].lx = s[i].x + dx; }
void Appli::note() { Place& p = r.ou[r.place]; p.pose = true; for (int i = 0; i < 3; i++) p.p[i] = { (LONG)std::lround(s[i].x), (LONG)std::lround(s[i].y) }; change(); }
void Appli::rassemble() { double c = 0, y = 0; for (int i = 0; i < r.combien; i++) { c += s[i].x / r.combien; y += s[i].y / r.combien; } range(c, y); note(); }
void Appli::combien(int n) { if (n == r.combien) return; double x = s[0].x, y = s[0].y; if (r.combien > 1) { x = y = 0; for (int i = 0; i < r.combien; i++) { x += s[i].x / r.combien; y += s[i].y / r.combien; } } for (int i = 0; i < n; i++) if (!peluche(r.habit[i])) r.habit[i] = 0; r.combien = n; range(x, y); for (auto& q : s) { q.depuis = q.derniere; q.fondu = 0; q.duree = .3f; } fenetres(); note(); if (pan) pan->rafraichit(); }
void Appli::habit(int i, int h) { if (h == r.habit[i] || !peluche(h)) return; r.habit[i] = h; if (s[i].h) { s[i].corps.prend(mod[h]); s[i].ecraseV = 2.2f; } change(); }
void Appli::taille(float t) { r.ou[r.place].taille = lim(t, 25, 400); change(); if (pan) pan->rafraichit(); }
void Appli::place(int p) {
  if (p == r.place) return; note(); r.place = p; bouge = false; Place& o = r.ou[p]; if (o.pose) for (int i = 0; i < 3; i++) { s[i].x = s[i].lx = o.p[i].x; s[i].y = s[i].ly = o.p[i].y; } else { RECT w = travailEn(s[0].x, s[0].y); if (p == FOND) range((w.left + w.right) / 2., w.bottom - 12); else rassemble(); } for (auto& q : s) { ferme(q); dedans(q); } fenetres(); note(); reveil = 0;
}
void Appli::options() { for (auto& q : s) if (q.h) { LONG_PTR e = GetWindowLongPtrW(q.h, GWL_EXSTYLE); if (lieu() != FOND) SetWindowLongPtrW(q.h, GWL_EXSTYLE, r.traverse && !bouge ? e | WS_EX_TRANSPARENT : e & ~WS_EX_TRANSPARENT); } secteur = true; SYSTEM_POWER_STATUS p; if (GetSystemPowerStatus(&p)) secteur = p.ACLineStatus != 0; change(); }
void Appli::deplace(bool oui) { if (bouge == oui) return; bouge = oui; if (r.place == FOND) for (auto& q : s) ferme(q); fenetres(); options(); reveil = 0; if (pan) pan->rafraichit(); } // en fond d'écran, la souris ne l'atteint pas : il passe devant le temps de le placer
void Appli::montre(bool oui) { cachee = !oui; son.pause(!danse || cachee || plein || session); fenetres(); reveil = 0; if (pan) pan->rafraichit(); }
void Appli::dedans(Simon& q) { float u = unite(q); POINT c = { (LONG)q.x, (LONG)(q.y - 6 * u) }, p = { (LONG)q.x, (LONG)(q.y - 1.5 * u) }; if (MonitorFromPoint(c, MONITOR_DEFAULTTONULL) || MonitorFromPoint(p, MONITOR_DEFAULTTONULL)) return; RECT w = travailEn(q.x, q.y); q.x = q.lx = lim((float)q.x, w.left + 5 * u, w.right - 5 * u); q.y = q.ly = lim((float)q.y, w.top + 13 * u, (float)w.bottom - 10); }
void Appli::ouvrePanneau(bool souris) { POINT p; GetCursorPos(&p); if (!souris && s[0].h) { RECT w = travailEn(s[0].x, s[0].y); p = { (LONG)s[0].x, (LONG)s[0].y }; if (p.x < w.left || p.x > w.right) p = { w.right, w.bottom }; } if (!pan) pan = new Panneau(*this); pan->ouvre(p); }

// ── la surveillance, deux fois par seconde
static bool pleinEcran(HMONITOR m) {
  HWND f = GetForegroundWindow(); if (!f || f == GetShellWindow() || f == GetDesktopWindow()) return false; wchar_t c[64] = L""; GetClassNameW(f, c, 64); for (auto x : { L"WorkerW", L"Progman", L"SimonPeluche", L"SimonPanneau", L"XamlExplorerHostIslandWindow", L"MultitaskingViewFrame", L"Windows.UI.Core.CoreWindow", L"ForegroundStaging", L"Shell_TrayWnd" }) if (!wcscmp(c, x)) return false;
  if (MonitorFromWindow(f, MONITOR_DEFAULTTONEAREST) != m) return false; if (GetWindowLongW(f, GWL_EXSTYLE) & WS_EX_LAYERED) return false; LONG st = GetWindowLongW(f, GWL_STYLE); if ((st & WS_CAPTION) == WS_CAPTION && IsZoomed(f)) return false; RECT r; MONITORINFO i = { sizeof i, {}, {}, 0 }; GetWindowRect(f, &r); GetMonitorInfoW(m, &i); return r.left <= i.rcMonitor.left && r.top <= i.rcMonitor.top && r.right >= i.rcMonitor.right && r.bottom >= i.rcMonitor.bottom;
}
void Appli::verifie() {
  double n = maintenant(); if (!rendu.vivant() && n - perduT > 3) { perduT = n; carte(); } bool mort = false; for (int i = 0; i < r.combien; i++) mort |= !s[i].h || !IsWindow(s[i].h); if (mort || (lieu() == FOND && !IsWindow(fondH))) { for (auto& q : s) ferme(q); fenetres(); }
  bool p = false; if (r.cachePlein && !bouge) { p = true; for (int i = 0; i < r.combien; i++) p &= pleinEcran(MonitorFromPoint({ (LONG)s[i].x, (LONG)(s[i].y - 5 * s[i].ech) }, MONITOR_DEFAULTTONEAREST)); } pleinN = p ? pleinN + 1 : 0; p = pleinN > 1; if (p != plein) { plein = p; son.pause(!danse || cachee || plein || session); fenetres(); reveil = 0; }
  bool c = lieu() != DEVANT && ecran && !cachee; if (c) { for (int i = 0; i < r.combien && c; i++) { Simon& q = s[i]; if (q.pris || !q.visible) c = false; for (int k = 0; k < 7 && c; k++) { static const float X[7] = { 0, -3, 3, 0, -4, 4, 0 }, Y[7] = { 6, 9, 9, 11, 3, 3, 1 }; POINT o = { (LONG)(q.x + X[k] * q.ech), (LONG)(q.y - Y[k] * q.ech) }; if (!MonitorFromPoint(o, MONITOR_DEFAULTTONULL)) continue; HWND h = WindowFromPoint(o); if (!h) { c = false; break; } HWND a = GetAncestor(h, GA_ROOT); int cloche = 0; if (a) DwmGetWindowAttribute(a, 14, &cloche, sizeof cloche); if (!a || cloche) { c = false; break; } wchar_t w[32] = L""; GetClassNameW(a, w, 32); if (!wcscmp(w, L"Progman") || !wcscmp(w, L"WorkerW") || !wcscmp(w, L"SimonPeluche") || !wcscmp(w, L"SimonPanneau") || a == GetDesktopWindow() || (GetWindowLongW(a, GWL_EXSTYLE) & WS_EX_LAYERED)) c = false; } } } if (c != couvert) { couvert = c; reveil = 0; if (!c) for (auto& q : s) q.toile.n = 0; } // caché derrière une autre fenêtre : il continue d'écouter, mais ne dessine presque plus
  bool a = !repos() && cadence() > 0; if (a != actif) { actif = a; struct { ULONG v, c, s; } e = { 1, 1, a ? 0u : 1u }; static auto f = (BOOL(WINAPI*)(HANDLE, int, void*, DWORD))(void*)GetProcAddress(GetModuleHandleW(L"kernel32.dll"), "SetProcessInformation"); if (f) f(GetCurrentProcess(), 4, &e, sizeof e); } // au repos, Windows le fait tourner sur les cœurs économes
  son.entretien(); if (sale) { if (saleT == 0) saleT = n; else if (n - saleT > 1) { sale = false; saleT = 0; r.ecrit(); } } if (pan && travail) pan->rafraichit();
  if (essai) { FILETIME a_, b_, k_, u_; GetProcessTimes(GetCurrentProcess(), &a_, &b_, &k_, &u_); double cpu = ((((ULONGLONG)k_.dwHighDateTime << 32) | k_.dwLowDateTime) + (((ULONGLONG)u_.dwHighDateTime << 32) | u_.dwLowDateTime)) * 1e-7; if (n - essaiT >= 1) { static FILE* f = _wfopen((Reglages::dossier() + L"\\essai.txt").c_str(), L"w"); double b = -1; son.battement(b); if (f) { fprintf(f, "%.2f images/s %.1f cpu %.1f%% danse %d %s t %.2f b %.2f bpm %.2f k %.2f lieu %d couvert %d plein %d cachee %d pos %.0f,%.0f ech %.1f travail %d dessin %.2f ms pose %.2f ms bord %d musique %ls carte %ls\n", n, nImages / (n - essaiT), (cpu - essaiC) / (n - essaiT) * 100, danse, d ? d->cle.c_str() : "", ta - base, b, bpm(), facteur(), lieu(), couvert, plein, cachee, s[0].x, s[0].y, s[0].ech, (int)travail, tDessin / std::max(1, nImages) * 1e3, tPose / std::max(1, nImages) * 1e3, nBord, son.musique() ? son.musique()->titre.c_str() : L"", rendu.carte()); tDessin = tPose = 0; fflush(f); } nImages = 0; essaiT = n; essaiC = cpu; } }
}

// ── la souris sur Simon
LRESULT CALLBACK Appli::P_simon(HWND h, UINT m, WPARAM w, LPARAM l) { if (m == WM_NCCREATE) SetWindowLongPtrW(h, GWLP_USERDATA, (LONG_PTR)((CREATESTRUCTW*)l)->lpCreateParams); Simon* q = (Simon*)GetWindowLongPtrW(h, GWLP_USERDATA); if (!q || !A_ || q->h != h) return DefWindowProcW(h, m, w, l); return A_->simon(*q, m, w, l); }
LRESULT Appli::simon(Simon& q, UINT m, WPARAM w, LPARAM l) {
  switch (m) {
    case WM_MOUSEACTIVATE: return MA_NOACTIVATE;
    case WM_SETCURSOR: SetCursor(LoadCursorW(nullptr, q.pris ? IDC_SIZEALL : IDC_HAND)); return TRUE;
    case WM_LBUTTONDOWN: GetCursorPos(&q.prise); q.appui = true; q.px = q.x; q.py = q.y; SetCapture(q.h); return 0;
    case WM_MOUSEMOVE: if (q.appui) { POINT c; GetCursorPos(&c); int dx = c.x - q.prise.x, dy = c.y - q.prise.y, seuil = MulDiv(5, dpiEn(c.x, c.y), 96); if (!q.pris && !r.verrou && dx * dx + dy * dy > seuil * seuil) { bool g = r.ensemble; for (int i = 0; i < r.combien; i++) if (g || &s[i] == &q) { s[i].pris = true; s[i].px = s[i].x; s[i].py = s[i].y; s[i].lx = s[i].x; s[i].ly = s[i].y; } reveil = 0; SetCursor(LoadCursorW(nullptr, IDC_SIZEALL)); } if (q.pris) for (int i = 0; i < r.combien; i++) if (s[i].pris) { s[i].x = s[i].px + dx; s[i].y = s[i].py + dy; } } return 0;
    case WM_LBUTTONUP: case WM_CAPTURECHANGED: { if (!q.appui) return 0; q.appui = false; bool tenait = q.pris; for (auto& x : s) if (x.pris) { x.pris = false; x.ecraseV = 3.2f; x.lx = x.x; x.ly = x.y; dedans(x); } if (m == WM_LBUTTONUP) ReleaseCapture(); if (tenait) note(); else if (m == WM_LBUTTONUP) { q.ecraseV = 2.4f; danser(!danse); } return 0; }
    case WM_RBUTTONUP: ouvrePanneau(true); return 0;
    case WM_MOUSEWHEEL: if (!r.verrou) taille(r.ou[r.place].taille * std::pow(1.08f, GET_WHEEL_DELTA_WPARAM(w) / 120.f)); return 0;
    case WM_DROPFILES: { wchar_t c[1024]; if (DragQueryFileW((HDROP)w, 0, c, 1024)) { ajoute(c); ouvrePanneau(true); } DragFinish((HDROP)w); return 0; }
    case WM_DPICHANGED: return 0; case WM_ERASEBKGND: return 1; case WM_CLOSE: return 0;
  }
  return DefWindowProcW(q.h, m, w, l);
}

// ── l'icône près de l'heure, et les messages de Windows
void Appli::iconeBarre(bool oui) { NOTIFYICONDATAW n = {}; n.cbSize = sizeof n; n.hWnd = maitre; n.uID = 1; n.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP; n.uCallbackMessage = M_TRAY; n.hIcon = (HICON)LoadImageW(inst, MAKEINTRESOURCEW(R_ICONE), IMAGE_ICON, GetSystemMetrics(SM_CXSMICON), GetSystemMetrics(SM_CYSMICON), LR_SHARED); lstrcpyW(n.szTip, L"Simon"); tray = Shell_NotifyIconW(oui ? NIM_ADD : NIM_DELETE, &n) && oui; }
void Appli::bulle(const wchar_t* t) { NOTIFYICONDATAW n = {}; n.cbSize = sizeof n; n.hWnd = maitre; n.uID = 1; n.uFlags = NIF_INFO; lstrcpyW(n.szInfoTitle, L"Simon est là"); lstrcpynW(n.szInfo, t, 256); n.dwInfoFlags = NIIF_USER; n.hBalloonIcon = icone; Shell_NotifyIconW(NIM_MODIFY, &n); }
void Appli::menu() {
  HMENU m = CreatePopupMenu(); AppendMenuW(m, MF_STRING, 1, danse ? L"Arrêter de danser" : L"Danser"); AppendMenuW(m, MF_STRING, 2, L"Réglages…"); AppendMenuW(m, MF_STRING, 3, cachee ? L"Montrer" : L"Cacher"); AppendMenuW(m, MF_SEPARATOR, 0, nullptr); AppendMenuW(m, MF_STRING, 4, L"Quitter"); SetMenuDefaultItem(m, 2, FALSE); POINT p; GetCursorPos(&p); SetForegroundWindow(maitre); modale = true; SetTimer(maitre, 1, 16, nullptr); int c = TrackPopupMenu(m, TPM_RETURNCMD | TPM_RIGHTBUTTON, p.x, p.y, 0, maitre, nullptr); KillTimer(maitre, 1); modale = false; PostMessageW(maitre, WM_NULL, 0, 0); DestroyMenu(m);
  if (c == 1) { if (cachee) montre(true); danser(!danse); } else if (c == 2) ouvrePanneau(true); else if (c == 3) montre(cachee); else if (c == 4) quitte();
}
LRESULT CALLBACK Appli::P_maitre(HWND h, UINT m, WPARAM w, LPARAM l) { if (A_ && A_->maitre == h) return A_->recoit(m, w, l); return DefWindowProcW(h, m, w, l); }
LRESULT Appli::recoit(UINT m, WPARAM w, LPARAM l) {
  if (barre && m == barre) { iconeBarre(true); for (auto& q : s) ferme(q); fenetres(); return 0; } // l'explorateur a redémarré
  switch (m) {
    case M_TRAY: if (LOWORD(l) == WM_LBUTTONUP) ouvrePanneau(true); else if (LOWORD(l) == WM_RBUTTONUP) menu(); return 0;
    case M_FICHIER: if (std::wstring* c = (std::wstring*)l) { ajoute(*c); delete c; } ouvrePanneau(false); return 0;
    case M_PRET: { travail = false; if (fil.joinable()) fil.join(); if (Musique* q = (Musique*)l) { mienne = *q; delete q; if (mienne->chemin == r.musique) { musique(); base = 0; for (auto& x : s) { x.depuis = x.derniere; x.fondu = 0; } if (!danse && !bouge) danser(true); } } else if (std::wstring* e = (std::wstring*)w) { erreur = nomDe(r.musique) + L" : " + *e; delete e; for (size_t i = 0; i < r.miennes.size(); i++) if (r.miennes[i] == r.musique) { r.miennes.erase(r.miennes.begin() + i); break; } r.musique.clear(); Musique a = son.musique(); if (a && a == mienne) r.musique = a->chemin; else musique(); change(); } if (pan) pan->rafraichit(); return 0; }
    case M_REVEILLE: if (cachee) montre(true); ouvrePanneau(false); return 0;
    case M_QUITTE: case WM_CLOSE: quitte(); return 0;
    case WM_ENDSESSION: if (w) { note(); r.ecrit(); } return 0;
    case WM_COPYDATA: { auto* c = (COPYDATASTRUCT*)l; if (c->dwData == 0x51 && c->cbData >= 2 && c->cbData < 8192) { std::wstring f((const wchar_t*)c->lpData, c->cbData / 2); while (!f.empty() && !f.back()) f.pop_back(); ajoute(f); ouvrePanneau(false); } return TRUE; }
    case WM_TIMER: if (w == 1 && modale) { double n = maintenant(), c = cadence(); if (c > 0 && n >= reveil) { double a = reveil; prochaine(c); image(lim((float)(n - a), .004f, .05f)); } } return 0;
    case WM_DISPLAYCHANGE: for (auto& q : s) { dedans(q); q.garde = {}; } vsyncT = 0; if (r.place == FOND) { for (auto& q : s) ferme(q); fenetres(); } return 0;
    case WM_WTSSESSION_CHANGE: if (w == 7 || w == 8) { session = w == 7; son.pause(!danse || cachee || plein || session); fenetres(); reveil = 0; } return 0;
    case WM_POWERBROADCAST: if (w == PBT_POWERSETTINGCHANGE) { auto* p = (POWERBROADCAST_SETTING*)l; if (p->DataLength >= 1) { ecran = p->Data[0] != 0; reveil = 0; } } else if (w == PBT_APMPOWERSTATUSCHANGE) { SYSTEM_POWER_STATUS q; if (GetSystemPowerStatus(&q)) secteur = q.ACLineStatus != 0; } else if (w == PBT_APMRESUMEAUTOMATIC) vsyncT = 0; return TRUE;
  }
  return DefWindowProcW(maitre, m, w, l);
}

int Appli::lance(HINSTANCE in, std::vector<std::wstring> mots) {
  A_ = this; inst = in; bool demarrage = false, fermer = false; std::wstring fichier; for (auto& m : mots) if (m == L"--demarrage") demarrage = true; else if (m == L"--quitter") fermer = true; else if (!m.empty() && m[0] != L'-') fichier = m; wchar_t e[8]; if (GetEnvironmentVariableW(L"SIMON_ESSAI", e, 8)) essai = _wtoi(e);
  HANDLE seul = CreateMutexW(nullptr, TRUE, L"Local\\SimonBureau"); if (GetLastError() == ERROR_ALREADY_EXISTS || fermer) { HWND h = nullptr; for (int i = 0; i < 20 && !h; i++) { h = FindWindowW(CLASSE_MAITRE, nullptr); if (!h && fermer) break; if (!h) Sleep(100); } if (h && fermer) { DWORD id; GetWindowThreadProcessId(h, &id); HANDLE p = OpenProcess(SYNCHRONIZE, FALSE, id); PostMessageW(h, M_QUITTE, 0, 0); if (p) { WaitForSingleObject(p, 5000); CloseHandle(p); } } else if (h && !demarrage) { DWORD id; GetWindowThreadProcessId(h, &id); AllowSetForegroundWindow(id); if (!fichier.empty()) { COPYDATASTRUCT c = { 0x51, (DWORD)(fichier.size() * 2 + 2), (void*)fichier.c_str() }; SendMessageTimeoutW(h, WM_COPYDATA, 0, (LPARAM)&c, SMTO_NORMAL, 3000, nullptr); } else PostMessageW(h, M_REVEILLE, 0, 0); } return 0; } // déjà ouvert : on le montre
  SetPriorityClass(GetCurrentProcess(), BELOW_NORMAL_PRIORITY_CLASS); CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED); r.lit(); auto q = ressource(R_DANSES); if (!q.first || !litDanses(q.first, q.second, danses)) { MessageBoxW(nullptr, L"Le fichier du logiciel est abîmé. Réinstalle-le.", L"Simon", MB_ICONERROR); return 1; }
  WNDCLASSEXW c = {}; c.cbSize = sizeof c; c.hInstance = inst; c.lpfnWndProc = P_simon; c.lpszClassName = L"SimonPeluche"; c.hCursor = LoadCursorW(nullptr, IDC_HAND); icone = c.hIcon = LoadIconW(inst, MAKEINTRESOURCEW(R_ICONE)); RegisterClassExW(&c); c.lpfnWndProc = P_maitre; c.lpszClassName = CLASSE_MAITRE; RegisterClassExW(&c);
  maitre = CreateWindowExW(WS_EX_TOOLWINDOW, CLASSE_MAITRE, L"Simon", WS_POPUP, 0, 0, 0, 0, nullptr, nullptr, inst, nullptr); barre = RegisterWindowMessageW(L"TaskbarCreated"); ChangeWindowMessageFilterEx(maitre, barre, MSGFLT_ALLOW, nullptr);
  if (!carte()) { MessageBoxW(nullptr, L"Simon a besoin de DirectX 11, et cet ordinateur ne l’a pas.\nMets à jour le pilote de ta carte graphique puis relance-le.", L"Simon", MB_ICONERROR); return 1; }
  if (HMODULE w = LoadLibraryW(L"wtsapi32.dll")) if (auto f = (BOOL(WINAPI*)(HWND, DWORD))(void*)GetProcAddress(w, "WTSRegisterSessionNotification")) f(maitre, 0); GUID g = { 0x6fe69556, 0x704a, 0x47a0, { 0x8f, 0x24, 0xc2, 0x8d, 0x93, 0x6f, 0xda, 0x47 } }; RegisterPowerSettingNotification(maitre, &g, DEVICE_NOTIFY_WINDOW_HANDLE); SYSTEM_POWER_STATUS ps; if (GetSystemPowerStatus(&ps)) secteur = ps.ACLineStatus != 0;
  for (int i = 0; i < 3; i++) s[i].i = i; POINT o = {}; RECT w = travailEn(o.x, o.y); s[0].x = s[0].y = 0; Place& pl = r.ou[r.place]; if (pl.pose) for (int i = 0; i < 3; i++) { s[i].x = s[i].lx = pl.p[i].x; s[i].y = s[i].ly = pl.p[i].y; dedans(s[i]); } else { float u = unite(s[0]); range(w.right - 9 * u, w.bottom - 24); }
  toutes = r.danse == L"*"; for (auto& x : danses) if (large(x.cle) == r.danse) d = &x; if (!d) d = &danses[0]; son.volume(r.muet ? 0 : r.volume / 100.f); for (auto& x : s) x.derniere = x.depuis = assise(0); fenetres(); iconeBarre(true); horloge = CreateWaitableTimerExW(nullptr, nullptr, 2, TIMER_ALL_ACCESS); if (!horloge) horloge = CreateWaitableTimerExW(nullptr, nullptr, 0, TIMER_ALL_ACCESS);
  if (Reglages::demarrage()) Reglages::demarrage(true); // s'il a changé de dossier, Windows le retrouve
  bool va = !demarrage || r.lancement; if (!fichier.empty()) ajoute(fichier); else if (!r.musique.empty()) { std::wstring f = r.musique; if (va) choisitMusique(f); } if (va) danser(true); if (r.premiere) { bulle(L"Attrape-le pour le déplacer. Clic droit sur lui : les persos, les danses, ta musique, les réglages."); change(); } SetProcessWorkingSetSize(GetCurrentProcess(), (SIZE_T)-1, (SIZE_T)-1);
  double avant = maintenant(); bool dort = true;
  for (;;) {
    MSG m; bool fin = false; while (PeekMessageW(&m, nullptr, 0, 0, PM_REMOVE)) { if (m.message == WM_QUIT) { fin = true; break; } if (pan && pan->touche(m)) continue; TranslateMessage(&m); DispatchMessageW(&m); } if (fin) break;
    double n = maintenant(); if (n >= controle) { verifie(); controle = n + .5; } double cd = cadence();
    if (cd <= 0) { dort = true; bool vite = lieu() != DEVANT || plein || sale || danse || essai; MsgWaitForMultipleObjectsEx(0, nullptr, vite ? 500 : 2000, QS_ALLINPUT, MWMO_INPUTAVAILABLE); if (danse) { double b; if (son.battement(b)) ta = b * facteur(); } continue; }
    if (dort || reveil == 0 || reveil > n + .5) { reveil = n; avant = n - .016; dort = false; }
    if (n < reveil - .0004) { LARGE_INTEGER t; t.QuadPart = -(LONGLONG)((reveil - n) * 1e7); SetWaitableTimer(horloge, &t, 0, nullptr, nullptr, FALSE); MsgWaitForMultipleObjectsEx(1, &horloge, 200, QS_ALLINPUT, MWMO_INPUTAVAILABLE); continue; }
    double prevu = reveil; prochaine(cd); image(lim((float)(prevu - avant), .001f, .25f)); avant = prevu; }
  note(); r.ecrit(); iconeBarre(false); arrete(); son.pause(true); delete pan; pan = nullptr; for (auto& x : s) ferme(x); rendu.ferme(); DestroyWindow(maitre); CloseHandle(seul); return 0;
}

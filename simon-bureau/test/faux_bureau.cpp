// Un faux bureau de Windows (Progman, icônes, fond d'écran) pour essayer les modes « bureau » et « fond d'écran » sous Wine.   faux_bureau 10|11
#include <windows.h>
#include <cstdlib>
#include <initializer_list>
static bool onze; static HWND prog, vue, devant_, derriere;
static LRESULT CALLBACK P(HWND h, UINT m, WPARAM w, LPARAM l) {
  if (m == 0x052C && h == prog && !derriere) { RECT r; GetWindowRect(h, &r); if (onze) { derriere = CreateWindowExW(0, L"WorkerW", L"fond", WS_CHILD | WS_VISIBLE | WS_CLIPSIBLINGS, 0, 0, r.right, r.bottom, h, nullptr, nullptr, nullptr); SetWindowPos(derriere, HWND_BOTTOM, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE); } else { devant_ = CreateWindowExW(WS_EX_TOOLWINDOW, L"WorkerW", L"icones", WS_POPUP, 0, 0, r.right, r.bottom, nullptr, nullptr, nullptr, nullptr); derriere = CreateWindowExW(WS_EX_TOOLWINDOW, L"WorkerW", L"fond", WS_POPUP | WS_VISIBLE, 0, 0, r.right, r.bottom, nullptr, nullptr, nullptr, nullptr); SetWindowPos(derriere, h, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE); (void)devant_; } return 0; }
  if (m == WM_PAINT) { PAINTSTRUCT p; HDC d = BeginPaint(h, &p); RECT r; GetClientRect(h, &r); HBRUSH b = CreateSolidBrush(h == vue ? RGB(250, 210, 90) : h == derriere ? RGB(70, 120, 110) : RGB(40, 70, 130)); FillRect(d, &r, b); DeleteObject(b); SetBkMode(d, TRANSPARENT); TextOutW(d, 4, 4, h == vue ? L"icones" : L"fond", h == vue ? 6 : 4); EndPaint(h, &p); return 0; }
  if (m == WM_WINDOWPOSCHANGING && GetWindowLongW(h, GWL_STYLE) & WS_POPUP) ((WINDOWPOS*)l)->flags |= h == prog ? SWP_NOZORDER : 0; if (m == WM_MOUSEACTIVATE) return MA_NOACTIVATE; if (m == WM_DESTROY && h == prog) PostQuitMessage(0); return DefWindowProcW(h, m, w, l);
}
int WINAPI WinMain(HINSTANCE i, HINSTANCE, LPSTR a, int) {
  onze = atoi(a) == 11; for (auto n : { L"Progman", L"WorkerW", L"SHELLDLL_DefView" }) { WNDCLASSW c = {}; c.lpfnWndProc = P; c.hInstance = i; c.lpszClassName = n; RegisterClassW(&c); } int L = GetSystemMetrics(SM_CXSCREEN), H = GetSystemMetrics(SM_CYSCREEN);
  prog = CreateWindowExW(WS_EX_TOOLWINDOW | (onze ? 0x00200000 : 0), L"Progman", L"Program Manager", WS_POPUP | WS_VISIBLE | WS_CLIPCHILDREN, 0, 0, L, H, nullptr, nullptr, i, nullptr); vue = CreateWindowExW(0, L"SHELLDLL_DefView", L"", WS_CHILD | WS_VISIBLE | WS_CLIPSIBLINGS, 20, 60, 120, 400, prog, nullptr, i, nullptr); SetWindowPos(prog, HWND_BOTTOM, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE);
  MSG m; while (GetMessageW(&m, nullptr, 0, 0)) DispatchMessageW(&m); return 0;
}

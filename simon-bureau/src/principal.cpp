#include "appli.h"
#include <shellapi.h>
int WINAPI wWinMain(HINSTANCE inst, HINSTANCE, PWSTR, int) {
  int n = 0; std::vector<std::wstring> v; if (PWSTR* a = CommandLineToArgvW(GetCommandLineW(), &n)) { for (int i = 1; i < n; i++) v.push_back(a[i]); LocalFree(a); }
  auto* a = new Appli; int c = a->lance(inst, v); ExitProcess((UINT)c); // tout est déjà rangé
}

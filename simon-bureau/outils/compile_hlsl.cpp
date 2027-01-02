// Compile les programmes d'image avec le vrai compilateur de Microsoft (d3dcompiler_47.dll, à côté) et les écrit en tableaux C.
#include <windows.h>
#include <d3dcompiler.h>
#include <cstdio>
#include <vector>
int main(int n, char** v) {
  auto f = (decltype(&D3DCompile))(void*)GetProcAddress(LoadLibraryA("d3dcompiler_47.dll"), "D3DCompile"); if (!f) { puts("pas de compilateur"); return 1; } FILE* g = fopen(v[1], "rb"); std::vector<char> s(1 << 20); size_t t = fread(s.data(), 1, s.size(), g); fclose(g); FILE* o = fopen(v[2], "wb"); fputs("// Fabriqué par outils/compile_hlsl.cpp à partir de velours.hlsl. Ne pas modifier.\n#pragma once\n", o);
  const char* P[][2] = { { "VS", "vs_4_1" }, { "PSCorps", "ps_4_1" }, { "PSPoil", "ps_5_0" }, { "VSOmbre", "vs_4_1" }, { "PSOmbre", "ps_4_1" } };
  for (auto& p : P) { ID3DBlob *b = nullptr, *e = nullptr; HRESULT h = f(s.data(), t, v[1], nullptr, nullptr, p[0], p[1], D3DCOMPILE_OPTIMIZATION_LEVEL3 | D3DCOMPILE_PACK_MATRIX_ROW_MAJOR, 0, &b, &e); if (e) printf("%s\n", (char*)e->GetBufferPointer()); if (FAILED(h)) { printf("%s : %08lx\n", p[0], h); return 1; } auto* d = (unsigned char*)b->GetBufferPointer(); size_t z = b->GetBufferSize(); fprintf(o, "static const unsigned char %s[%zu] = {", p[0], z); for (size_t i = 0; i < z; i++) fprintf(o, "%s%u,", i % 32 ? "" : "\n", d[i]); fputs("\n};\n", o); printf("%s %s %zu octets\n", p[0], p[1], z); }
  fclose(o); return 0;
}

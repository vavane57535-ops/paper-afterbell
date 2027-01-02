// g++ : lit des fichiers WAV mono 16 bits et affiche le tempo trouvé (essai sous Linux)
#include "../src/tempo.h"
#include <cstdio>
#include <cstring>
#include <cstdint>
int main(int n, char** a) { for (int i = 1; i < n; i++) { FILE* f = fopen(a[i], "rb"); if (!f) continue; std::vector<uint8_t> b(200 << 20); size_t t = fread(b.data(), 1, b.size(), f); fclose(f); int sr; memcpy(&sr, &b[24], 4); size_t k = 12; uint32_t l = 0; while (k + 8 < t) { memcpy(&l, &b[k + 4], 4); if (!memcmp(&b[k], "data", 4)) break; k += 8 + l; } k += 8; l = (uint32_t)((t - k) / 2); std::vector<float> x(l); for (uint32_t j = 0; j < l; j++) { int16_t v; memcpy(&v, &b[k + 2 * j], 2); x[j] = v / 32768.f; } Tempo T = trouveTempo(x.data(), l, sr); printf("%s : %.2f BPM, premier temps %.3f, %zu temps, coupe %.3f, sûr %d\n", a[i], T.bpm, T.temps[0], T.temps.size(), T.fin, T.sur); } }

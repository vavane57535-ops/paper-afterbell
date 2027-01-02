// L'atelier : dessine une suite de poses et l'écrit sur le disque (pour vérifier les danses sans lancer le logiciel).
//   atelier modele.peluche poses.bin sortie.raw largeur hauteur pixelsParUnité [tour] [n : n'écrire qu'une image sur n]
// poses.bin : nombre d'images, dt (float), puis NPOSE nombres par image. sortie : images BGRA à la suite.
#include <windows.h>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>
#include <cstring>
#include <chrono>
#include "../src/rendu.h"
static std::vector<uint8_t> fichier(const char* n) { std::vector<uint8_t> v; FILE* f = fopen(n, "rb"); if (!f) return v; fseek(f, 0, SEEK_END); v.resize(ftell(f)); fseek(f, 0, SEEK_SET); if (fread(v.data(), 1, v.size(), f)) {} fclose(f); return v; }
int main(int n, char** a) {
  if (n < 7) return 2; auto m = fichier(a[1]), p = fichier(a[2]); std::string genre = a[2]; if (genre == "assise" || genre == "portee") { int N = 8; float dt = .05f; p.resize(8 + N * NPOSE * 4); memcpy(p.data(), &N, 4); memcpy(p.data() + 4, &dt, 4); for (int i = 0; i < N; i++) { Pose e = genre == "assise" ? assise(i * .05) : portee(i * .05); memcpy(p.data() + 8 + i * NPOSE * 4, e.v, NPOSE * 4); } } Modele mo; if (!mo.lit(m.data(), m.size())) { puts("modèle illisible"); return 1; } Rendu r; if (!r.ouvre()) { puts("pas de Direct3D"); return 1; } int h = r.habille(mo, m.data() + m.size() - 640 * 480 * 4); printf("carte : %ls, habit %d\n", r.carte(), h);
  Corps c; c.prend(mo); int N; float dt; memcpy(&N, p.data(), 4); memcpy(&dt, p.data() + 4, 4); const float* q = (const float*)(p.data() + 8); int L = atoi(a[4]), H = atoi(a[5]); Plan pl; pl.L = L; pl.H = H; pl.s = (float)atof(a[6]); pl.cx = L / 2.f; pl.cy = H - pl.s * 1.3f; pl.tour = n > 7 ? (float)atof(a[7]) : 0; Toile t; FILE* f = fopen(a[3], "wb"); std::vector<uint8_t> im(L * H * 4); double d0 = 0; int un = n > 8 ? std::max(1, atoi(a[8])) : 1;
  for (int i = 0; i < N; i++) { Pose e; memcpy(e.v, q + i * NPOSE, sizeof e); c.resout(e, i ? dt : 0); if (i % un) continue; auto t0 = std::chrono::steady_clock::now(); r.dessine(c, h, pl, t); const uint8_t* px; int pas; Cadre k; std::fill(im.begin(), im.end(), 0); if (r.lit(t, true, px, pas, k)) { for (int y = 0; y < k.h; y++) memcpy(&im[((y + k.y) * L + k.x) * 4], px + y * pas, k.l * 4); r.rend(t); } d0 += std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); fwrite(im.data(), 1, im.size(), f); }
  fclose(f); printf("%d images, %.1f ms par image\n", N, d0 / N * 1000); return 0;
}

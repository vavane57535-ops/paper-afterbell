#include "danses.h"
#include <cstring>
static bool tourne(int i) { return i == BY || i == PG + 4 || i == PD + 4; }
bool litDanses(const uint8_t* d, size_t n, std::vector<Danse>& o) {
  if (n < 16 || memcmp(d, "DANS", 4)) return false; uint32_t h[3]; memcpy(h, d + 4, 12); size_t a = 16; if (h[2] <= NPOSE || h[2] > 64 || !h[1]) return false;
  for (uint32_t k = 0; k < h[0]; k++) { if (a + 72 > n) return false; Danse q; char s[33] = {}; memcpy(s, d + a, 16); q.cle = s; memset(s, 0, 33); memcpy(s, d + a + 16, 32); q.nom = s; float f[2]; uint32_t u[4]; memcpy(f, d + a + 48, 8); memcpy(u, d + a + 56, 16); a += 72; q.bpm = f[0]; q.debut = f[1]; q.reprise = (int)u[0]; q.temps = (int)u[1]; q.solo = (int)u[3]; q.pas = (int)h[1]; q.nc = (int)h[2]; size_t m = (size_t)q.total() * q.pas, b = m * q.nc * 2; if (!m || !u[2]) return false;
    for (uint32_t r = 0; r < u[2]; r++, a += b) { if (a + b > n) return false; Role w; w.q = (const int16_t*)(d + a); for (int i = 0; i < NPOSE; i++) if (tourne(i)) { float e = (w.q[(m - 1) * q.nc + i] - w.q[(size_t)q.reprise * q.pas * q.nc + i]) / 2048.f; w.tour[i] = 2 * PI * std::round(e / (2 * PI)); } q.roles.push_back(w); } // un tour entier fait pendant la danse n'est pas défait à la reprise
    o.push_back(std::move(q)); }
  return !o.empty();
}
int Danse::role(int qui, int combien) const { // le rôle « solo » est fait pour danser seul ; à trois, un couple garde sa place côte à côte et le troisième danse en solo
  int n = solo > 0 ? solo : (int)roles.size(); if (combien <= 1) return solo; if (solo == 2 && combien == 3) { const int q[3] = { 1, 0, 2 }; return q[qui % 3]; } return qui % n;
}
Instant Danse::a(int role, double t) const {
  const Role& w = roles[role]; int m = total() * pas, r0 = reprise * pas; double u = std::max(0., t) * pas; long long i = (long long)std::floor(u); float f = (float)(u - i), f2 = f * f, f3 = f2 * f, K[4] = { .5f * (-f + 2 * f2 - f3), .5f * (2 - 5 * f2 + 3 * f3), .5f * (f + 4 * f2 - 3 * f3), .5f * (-f2 + f3) };
  Instant o; for (int c = 0; c < NPOSE; c++) o.pose.v[c] = 0; for (int k = 0; k < 4; k++) { long long j = i - 1 + k; if (j < 0) j = reprise ? 0 : j + m; int n = 0; if (j >= m) { n = (int)((j - r0) / (m - r0)); j = r0 + (j - r0) % (m - r0); } const int16_t* q = w.q + j * nc; float g = K[k] / 2048.f; for (int c = 0; c < NPOSE; c++) o.pose.v[c] += g * q[c] + (n && w.tour[c] != 0 ? K[k] * n * w.tour[c] : 0); o.devant += g * q[NPOSE]; o.plan += g * q[nc > NPOSE + 1 ? NPOSE + 1 : NPOSE]; }
  return o;
}

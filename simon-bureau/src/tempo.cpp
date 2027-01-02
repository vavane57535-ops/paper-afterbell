#include "tempo.h"
#include <cmath>
#include <algorithm>
#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif
// Les attaques du son, cent fois par seconde : les graves (la grosse caisse) comptent le plus.
static std::vector<float> attaques(const float* x, size_t n, int sr) {
  int P = (int)std::lround(sr / 100.); size_t m = n / P; std::vector<float> o(m); double a = 1 - std::exp(-2 * M_PI * 150 / sr), l1 = 0, l2 = 0, av = 0, gp = 0, hp = 0; size_t k = 0;
  for (size_t i = 0; i < m; i++) { double g = 0, h = 0; for (int j = 0; j < P; j++, k++) { double v = x[k]; l1 += a * (v - l1); l2 += a * (l1 - l2); g += l2 * l2; double d = v - av; av = v; h += d * d; } g = std::log(1 + 2000 * g / P); h = std::log(1 + 2000 * h / P); o[i] = i ? (float)(std::max(0., g - gp) + .45 * std::max(0., h - hp)) : 0; gp = g; hp = h; }
  double s = 0; for (float v : o) s += v; s /= std::max<size_t>(1, m); for (float& v : o) v = std::max(0.f, v - (float)s); return o;
}
static double peigne(const std::vector<float>& e, double p, size_t n, double* ou = nullptr) { double M = -1, D = 0; int K = (int)((n - 2) / p); for (int d = 0; d < p; d++) { double s = 0; for (int k = 0; k < K; k++) { double q = d + k * p; size_t i = (size_t)q; double f = q - i; s += e[i] * (1 - f) + e[i + 1] * f; } s /= std::max(1, K); if (s > M) { M = s; D = d; } } if (ou) *ou = D; return M; }
Tempo trouveTempo(const float* x, size_t lx, int sr) {
  Tempo T; double dur = (double)lx / sr, H = std::lround(sr / 100.) / (double)sr; auto fixe = [&](double p, double d) { T.temps.clear(); while (d > p * .93) d -= p; for (double t = d; t < dur - .02; t += p) T.temps.push_back((float)std::max(0., t)); int m = (int)((dur + .03 - d) / p), n = m >= 16 ? m / 8 * 8 : m >= 4 ? m / 4 * 4 : std::max(1, m); T.bpm = (float)(60 / p); T.fin = (float)std::min(dur, d + n * p); };
  std::vector<float> e = attaques(x, lx, sr); size_t n = e.size(), court = std::min<size_t>(n, 6000); if (n < 300) { fixe(.5, 0); return T; }
  std::vector<double> A(260, 0.); for (int l = 28; l < 260; l++) { double s = 0; for (size_t i = 0; i + l < court; i++) s += e[i] * e[i + l]; A[l] = s / (court - l); }
  double M = 0; int p0 = 0; for (int l = 32; l <= 86; l++) { double b = 6000. / l, v = (A[l] + .6 * std::max({ A[2 * l - 1], A[2 * l], A[2 * l + 1] })) * std::exp(-.5 * std::pow(std::log2(b / 124) / .55, 2)); if (v > M) { M = v; p0 = l; } } if (!p0 || M <= 0) { fixe(.5, 0); return T; }
  // d'abord l'idée simple : un tempo parfaitement régulier (presque toutes les chansons enregistrées)
  double p = p0; const double Z[4][3] = { { .03, .0015, 1500 }, { .004, .0003, 4000 }, { .0008, .00005, 15000 }, { .0002, .00002, 40000 } }; for (auto& z : Z) { size_t N = std::min<size_t>(n, (size_t)z[2]); double m = -1, q = p; for (double k = -z[0]; k <= z[0] + 1e-9; k += z[1]) { double s = peigne(e, p * (1 + k), N); if (s > m) { m = s; q = p * (1 + k); } } p = q; if (N == n) break; }
  double d; double force = peigne(e, p, n, &d); for (int r : { 6, 4, 3 }) { double W = 0, X = 0, Y = 0, XX = 0, XY = 0; for (int k = 0;; k++) { double q = d + k * p; if (q + r + 1 >= n) break; double g = 0, t = 0; for (int i = std::max(0, (int)std::lround(q) - r); i <= (int)std::lround(q) + r; i++) { double v = (double)e[i] * e[i]; g += v; t += v * i; } if (g < 1e-6) continue; t /= g; g = std::sqrt(g); W += g; X += g * k; Y += g * t; XX += g * k * k; XY += g * k * t; } double D = W * XX - X * X; if (D < 1e-6) break; double q = (W * XY - X * Y) / D; if (std::fabs(q / p - 1) > .004) break; p = q; d = (Y - p * X) / W; }
  // puis l'idée souple : on suit les temps un par un, pour les morceaux joués par de vrais musiciens, qui accélèrent et ralentissent
  double mo = 0; for (float v : e) mo += (double)v * v; mo = std::sqrt(mo / n) + 1e-9; std::vector<float> S(n); std::vector<int> av(n, -1); int lo = (int)(p * .55), hi = (int)(p * 1.9); std::vector<float> pen(hi + 1, 0); for (int l = lo; l <= hi; l++) pen[l] = (float)(90 * std::pow(std::log2(l / p), 2));
  for (size_t i = 0; i < n; i++) { float b = 0; int q = -1; for (int l = lo; l <= hi && l <= (int)i; l++) { float v = S[i - l] - pen[l]; if (q < 0 || v > b) { b = v; q = (int)i - l; } } if (q >= 0 && b < 0 && i < (size_t)hi) { b = 0; q = -1; } S[i] = (float)(e[i] / mo) + (q >= 0 ? b : 0); av[i] = q; }
  size_t fin = n - 1; for (size_t i = n > (size_t)hi ? n - hi : 0; i < n; i++) if (S[i] > S[fin]) fin = i; std::vector<int> T2; for (int i = (int)fin; i >= 0; i = av[i]) T2.push_back(i); std::reverse(T2.begin(), T2.end()); double f2 = 0; for (int i : T2) f2 += std::max({ e[i], i ? e[i - 1] : 0.f, i + 1 < (int)n ? e[i + 1] : 0.f }); f2 /= std::max<size_t>(1, T2.size());
  double f1 = 0; int nb = 0; for (double q = d; q < n - 2; q += p) if (q >= 1) { int i = (int)std::lround(q); f1 += std::max({ e[i], e[i - 1], e[i + 1] }); nb++; } f1 /= std::max(1, nb); T.sur = force > 1.6 * 2 * mo * .25;
  fixe(p * H, d * H - .005); if (T2.size() > 24 && f2 > f1 * 1.35 && dur > 20) { // la grille régulière rate trop d'attaques : on garde le suivi, adouci
    std::vector<float> t(T2.size()); for (size_t i = 0; i < t.size(); i++) { double s = 0, w = 0; for (int k = -2; k <= 2; k++) { long j = (long)i + k; if (j < 0 || j >= (long)t.size()) continue; double g = 3 - std::abs(k); s += g * (T2[j] - k * p); w += g; } t[i] = (float)std::max(0., s / w * H - .005); } double pas = (t.back() - t.front()) / (t.size() - 1); while (t.front() > pas) t.insert(t.begin(), (float)(t.front() - pas)); while (t.back() + pas < dur) t.push_back((float)(t.back() + pas)); T.temps = t; T.bpm = (float)(60 / pas); int m = (int)t.size() - 1, k = m / 8 * 8; T.fin = t[std::max(1, k)]; }
  return T;
}

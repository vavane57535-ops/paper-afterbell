// g++ (Linux) : chaque danse, chaque rôle, chaque peluche, à 60 images par seconde. Vérifie que rien ne sort de la toile, que rien n'explose, et mesure le temps de calcul.
//   etendue res/simon.danses res/simon.peluche res/militaire.peluche
#include "../src/danses.h"
#include <cstdio>
#include <cstring>
#include <chrono>
static std::vector<uint8_t> fichier(const char* n) { std::vector<uint8_t> v; if (FILE* f = fopen(n, "rb")) { fseek(f, 0, SEEK_END); v.resize(ftell(f)); fseek(f, 0, SEEK_SET); if (!fread(v.data(), 1, v.size(), f)) v.clear(); fclose(f); } return v; }
int main(int n, char** a) {
  if (n < 4) return 2; auto d = fichier(a[1]); std::vector<Danse> D; if (!litDanses(d.data(), d.size(), D)) { puts("danses illisibles"); return 1; } int faute = 0;
  for (int k = 2; k < n; k++) { auto b = fichier(a[k]); Modele m; if (!m.lit(b.data(), b.size())) { puts("modèle illisible"); return 1; } std::vector<std::vector<const Sommet*>> par(m.os.size()); for (size_t i = 0; i < m.sommets.size(); i += 3) { auto& s = m.sommets[i]; int q = 0; for (int j = 1; j < 4; j++) if (s.w[j] > s.w[q]) q = j; par[s.o[q]].push_back(&s); }
    auto essai = [&](const char* nom, int role, double bpm, double duree, auto pose) { Corps c; c.prend(m); float x0 = 9, x1 = -9, y0 = 9, y1 = -9, saut = 0; std::vector<V3> av; double cout = 0; int im = 0; for (double t = 0; t < duree; t += 1 / 60., im++) { Pose p = pose(t); auto q0 = std::chrono::steady_clock::now(); c.resout(p, im ? 1 / 60.f : 0); cout += std::chrono::duration<double>(std::chrono::steady_clock::now() - q0).count(); float hx = p.v[HX]; for (size_t i = 0; i < par.size(); i++) for (auto* s : par[i]) { const float* M = &c.mat[i * 12]; float x = M[0] * s->p[0] + M[1] * s->p[1] + M[2] * s->p[2] + M[3] - hx, y = M[4] * s->p[0] + M[5] * s->p[1] + M[6] * s->p[2] + M[7]; x0 = std::min(x0, x); x1 = std::max(x1, x); y0 = std::min(y0, y); y1 = std::max(y1, y); if (!std::isfinite(x + y)) faute++; }
        if (im > 20) for (size_t i = 0; i < 11 + 4 && i < av.size(); i++) saut = std::max(saut, longueur(c.pos[i] - av[i])); av = c.pos; }
      bool ok = x0 > -8.75f / 1.0f && x1 < 8.75f && y0 > -1.5f && y1 < 16.1f && saut < 1.5f; faute += !ok; printf("%-9s rôle %d %-22s x %5.1f…%4.1f  y %5.1f…%4.1f  plus grand pas %.2f  %.0f µs par image%s\n", nom, role, strrchr(a[k], '/') ? strrchr(a[k], '/') + 1 : a[k], x0, x1, y0, y1, saut, cout / im * 1e6, ok ? "" : "  <<<"); (void)bpm; };
    for (auto& q : D) for (size_t r = 0; r < q.roles.size(); r++) essai(q.cle.c_str(), (int)r, q.bpm, (q.total() + q.temps) * 60 / q.bpm, [&](double t) { return q.a((int)r, t * q.bpm / 60).pose; });
    essai("assise", 0, 0, 12, [](double t) { return assise(t); }); essai("portee", 0, 0, 12, [](double t) { return portee(t); }); }
  printf(faute ? "%d FAUTE(S)\n" : "tout tient dans la toile\n", faute); return faute != 0;
}

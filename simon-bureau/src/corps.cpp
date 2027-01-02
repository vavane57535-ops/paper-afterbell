#include "corps.h"
#include <cstring>
#include <cstdlib>

bool Modele::lit(const uint8_t* d, size_t n) {
  // « SIMP », nombre d'os, de sommets, d'indices, d'indices à poils ; puis les os (16 lettres, parent, place), les sommets, les faces
  if (n < 20 || memcmp(d, "SIMP", 4)) return false; uint32_t h[4]; memcpy(h, d + 4, 16); size_t a = 20; if (n < a + h[0] * 32 + h[1] * sizeof(Sommet) + h[2] * 2) return false;
  os.clear(); for (uint32_t i = 0; i < h[0]; i++, a += 32) { char nom[17] = {}; memcpy(nom, d + a, 16); int32_t p; memcpy(&p, d + a + 16, 4); float q[3]; memcpy(q, d + a + 20, 12); os.push_back({ nom, p, { q[0], q[1], q[2] } }); }
  sommets.resize(h[1]); memcpy(sommets.data(), d + a, h[1] * sizeof(Sommet)); a += h[1] * sizeof(Sommet); faces.resize(h[2]); memcpy(faces.data(), d + a, h[2] * 2); poilus = h[3];
  float large = 0; for (auto& s : sommets) large = std::max(large, std::hypot(s.p[0], s.p[2])); cote = std::max(8.75f, large * 1.1f + 3.3f);
  const char* P[2] = { "pied_G", "pied_D" }; for (int j = 0; j < 2; j++) { int k = os_(P[j]); semelle[j].clear(); if (k < 0) return false; for (int a = -4; a <= 4; a++) for (int b = -2; b <= 2; b++) { Q4 q = angles(a * .3f, 0, b * .3f); V3 m; float y = 9; for (auto& s : sommets) { int g = 0; for (int i = 1; i < 4; i++) if (s.w[i] > s.w[g]) g = i; if (s.o[g] != k) continue; V3 v = V3{ s.p[0], s.p[1], s.p[2] } - os[k].place; if ((q * v).y < y) { y = (q * v).y; m = v; } } bool deja = false; for (auto& v : semelle[j]) deja |= longueur(v - m) < .02f; if (!deja && y < 9) semelle[j].push_back(m); } }
  return true;
}
int Modele::os_(const char* nom) const { for (size_t i = 0; i < os.size(); i++) if (os[i].nom == nom) return (int)i; return -1; }

static float plusPres(float de, float vers) { return vers + 2 * PI * std::round((de - vers) / (2 * PI)); }
Pose fond(const Pose& a, const Pose& b, float k) {
  if (k <= 0) return a; if (k >= 1) return b; Pose r; for (int i = 0; i < NPOSE; i++) { float q = b.v[i]; if (i == BY || i == PG + 4 || i == PD + 4) q = plusPres(a.v[i], q); r.v[i] = mele(a.v[i], q, k); } return r;
}
Pose assise(double t, float genou) {
  Pose e = {}; float s = (float)std::sin(t * .9) * .012f; e.v[HY] = 1.46f; e.v[HZ] = -.45f; e.v[BX] = .02f + s; e.v[BZ] = .02f; e.v[TX] = .04f + s; e.v[TZ] = -.01f; e.v[NX] = .03f; e.v[NZ] = .05f + .02f * (float)std::sin(t * .37);
  for (int i = 0; i < 2; i++) { float c = i ? -1.f : 1.f; e.met(PG + 6 * i, { c * 2.28f, .8f, 1.35f }); e.v[PG + 6 * i + 4] = c * .20f; e.met(MG + 3 * i, { c * 1.96f, 2.86f, .92f }); e.met(KG + 3 * i, { c, .1f, -.6f }); e.met(GG + 3 * i, { c * .55f, genou, 1 }); }
  return e;
}
Pose portee(double t) { // pendue par la tête : bras un peu levés, jambes qui pendent
  Pose e = {}; float s = (float)std::sin(t * 2.1) * .03f; e.v[HY] = 3.3f; e.v[BX] = .10f; e.v[TX] = .03f; e.v[NX] = -.10f + s; e.v[NZ] = s;
  for (int i = 0; i < 2; i++) { float c = i ? -1.f : 1.f, q = (float)std::sin(t * 3.1 + i * 2.4) * .22f; e.met(PG + 6 * i, { c * (1.25f + .1f * s), .55f + .12f * q, .30f + q }); e.v[PG + 6 * i + 3] = .45f; e.v[PG + 6 * i + 4] = c * .25f; e.met(MG + 3 * i, { c * 3.25f, 5.0f + .35f * q, .75f }); e.met(KG + 3 * i, { c * .4f, -1, -.4f }); e.met(GG + 3 * i, { c * .5f, .1f, 1 }); }
  return e;
}

void Corps::prend(const Modele& m) {
  mod = &m; size_t n = m.os.size(); pos.assign(n, {}); rot.assign(n, {}); mat.assign(n * 12, 0); off.resize(n); for (size_t i = 0; i < n; i++) off[i] = m.os[i].parent < 0 ? m.os[i].place : m.os[i].place - m.os[m.os[i].parent].place;
  iBas = m.os_("bassin"); iVen = m.os_("ventre"); iTor = m.os_("torse"); iTet = m.os_("tete"); const char* B[2][3] = { { "bras_G", "avant_G", "main_G" }, { "bras_D", "avant_D", "main_D" } }, *J[2][3] = { { "cuisse_G", "jambe_G", "pied_G" }, { "cuisse_D", "jambe_D", "pied_D" } };
  for (int s = 0; s < 2; s++) for (int k = 0; k < 3; k++) { br[s][k] = m.os_(B[s][k]); ja[s][k] = m.os_(J[s][k]); }
  // les mèches : un ressort par os souple. Les pointes et l'épi flottent, la frange bouge à peine
  // noms : « m3_0 » une mèche, « epi_0 » l'épi, « q1_0 » une queue (elle tient sa forme), « p1_0 » ce qui pend (nattes, très longs cheveux)
  meches.clear(); mou.assign(n, 0); for (size_t i = 0; i < n; i++) { const std::string& nom = m.os[i].nom; bool epi = nom.rfind("epi", 0) == 0, num = isdigit((unsigned char)nom[1]), queue = nom[0] == 'q' && num, pend = nom[0] == 'p' && num; if (!epi && !queue && !pend && !(nom[0] == 'm' && num)) continue; mou[i] = 1;
    for (size_t j = i + 1; j < n; j++) if (m.os[j].parent == (int)i) { Meche q; q.os = (int)i; q.l = longueur(off[j]); q.d = norme(off[j]); bool front = m.os[i].place.z > .9f && !epi, arr = m.os[i].place.z < -1.6f; q.w = epi ? 15.f : front ? 25.f : arr ? 15.f : 18.f; q.z = epi ? .22f : front ? .42f : .30f; q.max = epi ? .75f : front ? .14f : .42f; if (queue) { q.w = 12; q.z = .24f; q.max = .6f; q.sol = true; } if (pend) { q.w = 10.5f; q.z = .26f; q.max = .8f; q.pend = .72f; q.sol = true; } meches.push_back(q); break; } }
  oublie();
}
// La tête et le ventre sont ronds : une main qui les traverserait glisse devant
V3 Corps::horsTete(V3 m, float r) const {
  struct { int o; V3 c, d; } B[2] = { { iTet, { 0, 2.22f, .05f }, { 2.62f, 2.30f, 2.22f } }, { iTor, { 0, -.35f, 0 }, { 1.55f, 1.70f, 1.16f } } };
  for (auto& b : B) { Q4 q = rot[b.o]; V3 p = q.inv() * (m - pos[b.o]) - b.c, d = b.d + V3{ r, r, r }; float k = (p.x * p.x) / (d.x * d.x) + (p.y * p.y) / (d.y * d.y) + (p.z * p.z) / (d.z * d.z); if (k >= 1) continue; float f = 1 - (p.x * p.x) / (d.x * d.x) - (p.y * p.y) / (d.y * d.y); // on la sort par devant si elle y est presque, sinon par le plus court
    V3 av{ p.x, p.y, d.z * std::sqrt(std::max(f, 0.f)) }, co = p * (1 / std::sqrt(std::max(k, 1e-3f))); float g = doux((p.z + .9f) / 1.3f); p = mele(co, av, g); m = pos[b.o] + q * (p + b.c); }
  return m;
}
// deux os vers une cible ; la peluche est molle, le membre s'étire un peu quand c'est trop loin
void Corps::membre(const int* o, V3 but, V3 coude) {
  int P = mod->os[o[0]].parent; V3 a = pos[P] + rot[P] * off[o[0]]; float l1 = longueur(off[o[1]]), l2 = longueur(off[o[2]]); V3 D = but - a; float L = std::max(.3f, longueur(D)); if (mollesse > 0) { float mx = (l1 + l2) * .99f + (1 - mollesse) * 9; if (L > mx) { D = D * (mx / L); but = a + D; L = mx; } } // secouée, elle ne perd ni ses mains ni ses chaussures
  float bon = (l1 + l2) * .97f; if (o[0] == br[0][0] || o[0] == br[1][0]) if (L > bon) { float mx = bon * (1 + .2f * std::tanh((L / bon - 1) / .2f)); V3 c = a + D * (mx / L); but = mele(c, but, lim(longueur(horsTete(c, .55f) - c) / .5f)); D = but - a; L = std::max(.3f, longueur(D)); } // un bras s'étire un peu, jamais au point que la main quitte la manche (sauf s'il fallait passer à travers la tête)
  float et = std::max(1.f, L / bon); D = norme(D); float p = l1 * et * l1 * et, q = l2 * et * l2 * et, x = lim((p - q + L * L) / (2 * L), -l1 * et, l1 * et), h = std::sqrt(std::max(0.f, p - x * x));
  V3 N = norme(coude - D * point(coude, D)), M = a + D * x + N * h; Q4 base = rot[P]; rot[o[0]] = entre(base * norme(off[o[1]]), norme(M - a)) * base; rot[o[1]] = entre(rot[o[0]] * norme(off[o[2]]), norme(but - M)) * rot[o[0]]; pos[o[0]] = a; pos[o[1]] = M; pos[o[2]] = but; rot[o[2]] = rot[o[1]];
}
void Corps::resout(const Pose& e, float dt, V3 pousse) {
  const float* v = e.v; pos[0] = {}; rot[0] = {}; rot[iBas] = angles(v[BX], v[BY], v[BZ]); pos[iBas] = { v[HX], v[HY] + .2f, v[HZ] }; rot[iTor] = angles(v[BX] + v[TX], v[BY] + v[TY], v[BZ] + v[TZ]); rot[iVen] = mele(rot[iBas], rot[iTor], .5f);
  for (int i : { iVen, iTor, iTet }) pos[i] = pos[mod->os[i].parent] + rot[mod->os[i].parent] * off[i];
  rot[iTet] = angles(v[NX] + v[BX] * .35f + v[TX] * .35f, v[NY] + v[BY] + v[TY] * .75f, v[NZ] + v[BZ] * .35f + v[TZ] * .35f);
  V3 but[4]; for (int s = 0; s < 2; s++) { but[s] = e.v3(MG + 3 * s); but[2 + s] = e.v3(PG + 6 * s); }
  // les danses sont réglées pour une chaussure type (outils/releve_pose.py, « semelle ») : chacun pose la sienne, ni dans le sol ni au-dessus
  for (int s = 0; s < 2; s++) { const float* f = v + PG + 6 * s; Q4 q = angles(f[3], 0, f[5]); float bas = 9, ca = std::cos(f[3]), sa = std::sin(f[3]), dit = std::min(-.8f * ca - 2.05f * sa, -.8f * ca + sa) - .8f * std::fabs(std::sin(f[5])); for (auto& p : mod->semelle[s]) bas = std::min(bas, (q * p).y); if (bas < 9) but[2 + s].y += lim(dit - bas, -.35f, .35f); }
  if (mollesse > 0 && dt > 0) { if (!mous) { for (int i = 0; i < 4; i++) { mp[i] = but[i]; mv[i] = {}; } mous = true; } int n = std::max(1, (int)std::ceil(dt * 240)); float h = dt / n; for (int i = 0; i < 4; i++) { float w = i < 2 ? 15.f : 11.f, z = .24f; for (int k = 0; k < n; k++) { mv[i] += ((but[i] - mp[i]) * (w * w) + pousse) * h; mv[i] *= std::exp(-2 * z * w * h); mp[i] += mv[i] * h; } V3 d = mp[i] - but[i]; float l = longueur(d), m = 1.45f; if (l > m) { mp[i] = but[i] + d * (m / l); } but[i] = mele(but[i], mp[i], mollesse); } } else mous = false;
  for (int s = 0; s < 2; s++) { membre(br[s], horsTete(but[s], .50f), e.v3(KG + 3 * s)); membre(ja[s], but[2 + s], e.v3(GG + 3 * s)); const float* f = v + PG + 6 * s; rot[ja[s][2]] = angles(f[3], f[4], f[5]); }
  souple(dt, pousse, v[NY] + v[BY] + v[TY] * .75f); for (size_t i = 0; i < pos.size(); i++) { Q4 q = rot[i]; V3 t = pos[i] - q * mod->os[i].place, X = q * V3{ 1, 0, 0 }, Y = q * V3{ 0, 1, 0 }, Z = q * V3{ 0, 0, 1 }; float* m = &mat[i * 12]; m[0] = X.x; m[1] = Y.x; m[2] = Z.x; m[3] = t.x; m[4] = X.y; m[5] = Y.y; m[6] = Z.y; m[7] = t.y; m[8] = X.z; m[9] = Y.z; m[10] = Z.z; m[11] = t.z; }
}
// une masse au bout d'un ressort, calculée 240 fois par seconde : même mouvement à 30 ou à 144 images
void Corps::souple(float dt, V3 pousse, float lacet) {
  int n = std::max(1, (int)std::ceil(dt * 240)); float h = dt / n; size_t k = 0; Q4 droit = angles(0, lacet, 0);
  for (size_t i = 0; i < pos.size(); i++) { if (!mou[i]) continue; int P = mod->os[i].parent; pos[i] = pos[P] + rot[P] * off[i]; rot[i] = rot[P]; if (k >= meches.size() || meches[k].os != (int)i) continue;
    Meche& m = meches[k++]; V3 r0 = rot[P] * m.d, r = m.pend > 0 ? norme(mele(r0, droit * m.d, m.pend)) : r0, b = pos[i] + r * m.l; if (!m.vu || dt <= 0) { m.p = b; m.v = {}; m.r0 = b; m.vu = true; } else for (int j = 1; j <= n; j++) { V3 x = mele(m.r0, b, (float)j / n) - m.p; m.v += (x * (m.w * m.w) + pousse) * h; m.v *= std::exp(-2 * m.z * m.w * h); m.p += m.v * h; V3 e = m.p - mele(m.r0, b, (float)j / n); float le = longueur(e), mx = m.l * 1.15f; if (le > mx) { m.p -= e * (1 - mx / le); m.v *= .9f; } } m.r0 = b;
    V3 x = norme(m.p - pos[i]); float a = std::acos(lim(point(x, r), -1, 1)), mx = m.max * (1 + .8f * mollesse), g = mx * std::tanh(a / mx); x = a > 1e-4f ? mele(Q4{}, entre(r, x), g / a) * r : r;
    if (m.sol) { float y = (.52f - pos[i].y) / m.l; if (x.y < y) { y = lim(y, -1, .8f); V3 loin = pos[i] - pos[iTor]; if (m.pend > 0) loin = droit * V3{ 0, 0, -1 }; loin.y = 0; loin = norme(loin); V3 h = norme(V3{ x.x, 0, x.z } * .3f + loin * .9f); float f = std::sqrt(1 - y * y); x = { h.x * f, y, h.z * f }; } } // elle se couche par terre, derrière elle
    if (m.pend > 0) { Q4 b = mele(rot[P], droit, mou[P] ? 1 : m.pend); rot[i] = entre(b * m.d, x) * b; continue; } // un grand pan de cheveux reste bien à plat dans son dos, il ne vrille pas
    if (x.x != r0.x || x.y != r0.y || x.z != r0.z) rot[i] = entre(r0, x) * rot[P]; }
}

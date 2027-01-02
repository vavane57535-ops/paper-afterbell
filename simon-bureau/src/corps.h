// Le corps de la peluche : squelette, membres mous, mèches à ressorts. Rien ici ne dépend de Windows.
#pragma once
#include <vector>
#include <string>
#include <cstdint>
#include "maths.h"

struct Sommet { float p[3]; int8_t n[4]; uint8_t c[4], m[4], o[4], w[4]; };
struct OsRepos { std::string nom; int parent; V3 place; };
struct Modele { // une peluche cousue (res/*.peluche)
  std::vector<OsRepos> os; std::vector<Sommet> sommets; std::vector<uint16_t> faces; uint32_t poilus = 0; std::vector<V3> semelle[2]; float cote = 8.75f; // le dessous de ses chaussures ; la place qu'il lui faut de chaque côté, queue et cheveux compris
  bool lit(const uint8_t* d, size_t n); int os_(const char* nom) const;
};

// Une pose : tout ce qu'une danse décide. Longueurs en unités de la peluche (debout, elle en fait 13), angles en radians.
enum { HX, HY, HZ, BY, BX, BZ, TY, TX, TZ, NY, NX, NZ, PG, PD = PG + 6, MG = PD + 6, MD = MG + 3, KG = MD + 3, KD = KG + 3, GG = KD + 3, GD = GG + 3, NPOSE = GD + 3 };
// H hanches (place) · B bassin · T buste · N nuque (lacet, tangage, roulis) · P pied (place, tangage, lacet, roulis) · M main · K vers où va le coude · G vers où va le genou ; G gauche, D droite
struct Pose { float v[NPOSE]; V3 v3(int i) const { return { v[i], v[i + 1], v[i + 2] }; } void met(int i, V3 a) { v[i] = a.x; v[i + 1] = a.y; v[i + 2] = a.z; } };
Pose fond(const Pose& a, const Pose& b, float k); // d'une pose à l'autre, les tours complets ne se déroulent pas
Pose assise(double t, float genou = 0);
Pose portee(double t);

struct Meche { int os; float l, w, z, max, pend = 0; bool sol = false; V3 d, p, v, r0; bool vu = false; }; // pend : 0, elle tient au crâne ; 1, elle pend tout droit · sol : elle se pose par terre au lieu de le traverser
class Corps {
public:
  const Modele* mod = nullptr; std::vector<V3> pos; std::vector<Q4> rot; std::vector<float> mat; // 12 nombres par os
  void prend(const Modele& m); void resout(const Pose& p, float dt, V3 pousse = {}); void oublie() { for (auto& m : meches) m.vu = false; mous = false; }
  float mollesse = 0; // 0 : les membres obéissent ; 1 : ils pendent et traînent (quand on la porte)
private:
  std::vector<V3> off; std::vector<Meche> meches; std::vector<uint8_t> mou; int iBas, iVen, iTor, iTet, br[2][3], ja[2][3]; bool mous = false; V3 mp[4], mv[4];
  void membre(const int* o, V3 but, V3 coude); void souple(float dt, V3 pousse, float lacet); V3 horsTete(V3 m, float r) const;
};

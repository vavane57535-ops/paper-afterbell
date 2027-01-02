// Les danses : des poses enregistrées, rangées par temps de musique (res/simon.danses, fabriqué par outils/danses.py).
#pragma once
#include <string>
#include <vector>
#include "corps.h"
struct Instant { Pose pose; float devant = 0, plan = 0; }; // « devant » : de combien il s'avance pour son solo ; « plan » : qui cache l'autre quand ils se croisent
struct Role { const int16_t* q = nullptr; float tour[NPOSE] = {}; };
struct Danse {
  std::string cle, nom; float bpm = 120, debut = 0; int reprise = 0, temps = 0, solo = 0; std::vector<Role> roles; // au premier passage elle part de 0, ensuite elle reprend à « reprise »
  int total() const { return reprise + temps; } Instant a(int role, double t) const; int role(int qui, int combien) const;
  int pas = 16, nc = 0;
};
bool litDanses(const uint8_t* d, size_t n, std::vector<Danse>& o); // « d » doit rester en mémoire

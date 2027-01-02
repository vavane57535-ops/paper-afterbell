// Le son : lire une musique en boucle sans accroc, savoir à tout instant où elle en est, ouvrir les fichiers du joueur.
#pragma once
#include <string>
#include <vector>
#include <memory>
#include <mutex>
#include <atomic>
#include <functional>
#include "tempo.h"
struct Morceau { // une musique prête à jouer : 44 100 images par seconde, deux voix
  std::wstring chemin, titre; const int16_t* pcm = nullptr; size_t n = 0; float gain = 1; double reprise = 0, fin = 0; // la boucle, en secondes : au bout, on revient à « reprise »
  std::vector<float> temps; float bpm = 120; int tempsReprise = 0, tempsFin = 0; bool deLaDanse = false; // l'instant de chaque temps
  std::vector<int16_t> memoire; void* fichier = nullptr; void* vue = nullptr; ~Morceau();
  double battement(double s) const; // des secondes aux temps de musique
};
using Musique = std::shared_ptr<Morceau>;
Musique ouvreIntegree(const uint8_t* ogg, size_t n, const wchar_t* titre, double bpm, double debut, int reprise, int total);
Musique ouvreFichier(const std::wstring& chemin, std::wstring& erreur, std::atomic<bool>& arret, std::atomic<int>& avance); // lent : à appeler dans un fil à part
class Son {
public:
  ~Son(); void joue(Musique m, bool depuisLeDebut = true); void pause(bool p); void volume(float v) { vol = v; } Musique musique() const { return m; } bool enPause() const { return stop; }
  bool battement(double& b);     // où en est la musique, en temps, sans jamais revenir en arrière ; faux si rien ne joue
  void entretien();              // ferme la sortie audio quand elle ne sert plus, la rouvre si l'appareil a changé
  void remplit(float* o, unsigned n); bool muet() const { return sourd; }
private:
  Musique m, avant; double posAvant = 0; std::mutex cle; struct ma_device* dev = nullptr; std::atomic<float> vol{ .5f }; float vu = 0, fondu = 1, niveau = 1; std::atomic<bool> stop{ true }; size_t pos = 0; long long tours = 0; std::atomic<unsigned> bat{ 0 }; double hPos = 0; long long hT = 0, hTours = 0; bool sourd = false; unsigned long long calme = 0, essai = 0; double latence = .04; bool ouvre(); void ferme();
};

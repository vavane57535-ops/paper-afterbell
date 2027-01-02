// Les réglages, gardés dans %APPDATA%\Simon\reglages.ini, et le lancement avec Windows.
#pragma once
#include <windows.h>
#include <string>
#include <vector>
enum { DEVANT, BUREAU, FOND };
struct Place { float taille = 100; bool pose = false; POINT p[3] = {}; }; // un emplacement par façon d'être à l'écran
struct Reglages {
  std::wstring danse = L"trio", musique; std::vector<std::wstring> miennes; int volume = 45; bool muet = false; int allure = 0;
  int combien = 1, habit[3] = { 0, 1, 0 }; int place = DEVANT; Place ou[3]; bool ensemble = true, verrou = false, traverse = false, ombre = true; int cadence = 60; bool lancement = false, cachePlein = true, batterie = true, premiere = true;
  void lit(); void ecrit() const; static bool demarrage(); static void demarrage(bool oui); static std::wstring dossier();
};

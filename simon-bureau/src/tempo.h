// Trouver le tempo d'une musique : où tombe chaque temps, seconde par seconde. Ne dépend pas de Windows.
#pragma once
#include <vector>
#include <cstddef>
struct Tempo { float bpm = 120; std::vector<float> temps; float fin = 0; bool sur = false; }; // « temps » : l'instant de chaque temps, en secondes ; « fin » : où couper pour boucler sur des mesures entières
Tempo trouveTempo(const float* mono, size_t n, int cadence);

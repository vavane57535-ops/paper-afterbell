// Le programme : les Simon, la danse, la musique, et ce que le panneau a le droit de changer.
#pragma once
#include <windows.h>
#include <array>
#include <atomic>
#include <thread>
#include "danses.h"
#include "rendu.h"
#include "reglages.h"
#include "son.h"
constexpr int PERSOS = 9; extern const wchar_t* const PERSO[PERSOS]; // les peluches, dans l'ordre du panneau et des ressources
struct Simon {
  HWND h = nullptr; int i = 0; Corps corps; Toile toile; POINT orig[ANNEAU] = {}; double x = 0, y = 0;                   // (x, y) : le point entre ses pieds, en pixels d'écran
  float tenu = 0, ecrase = 0, ecraseV = 0, penche = 0, pencheV = 0, ech = 24, fondu = 1, duree = .3f; bool appui = false, pris = false, visible = false; POINT prise = {}; double px = 0, py = 0, vx = 0, vy = 0, lx = 0, ly = 0; // dans la main
  HDC dc = nullptr; HBITMAP dib = nullptr; HGDIOBJ vieux = nullptr; uint8_t* pix = nullptr; int L = 0, H = 0; Cadre peint, garde; double gardeT = 0; Pose depuis = {}, derniere = {}; float plan = 0;
};
class Panneau;
class Appli {
public:
  Reglages r; std::vector<Danse> danses; Son son; Rendu rendu; std::array<Simon, 3> s; bool danse = false; HINSTANCE inst = nullptr; std::wstring erreur;
  int lance(HINSTANCE inst, std::vector<std::wstring> mots);
  // ce que le panneau demande
  void danser(bool oui); void choisitDanse(const std::wstring& cle); void choisitMusique(const std::wstring& chemin); void importe(); void ajoute(const std::wstring& chemin); void oublie(size_t i); void combien(int n); void habit(int i, int h); void taille(float t); void place(int p); void volume(int v, bool muet); void rassemble(); void allure(int a); void options(); void deplace(bool oui); void montre(bool oui); void quitte() { PostQuitMessage(0); } void ouvrePanneau(bool souris);
  const Danse* enCours() const { return d; } float bpm() const; bool attente() const { return travail; } int secondes() const { return avance; } bool cache() const { return cachee; } bool deplacement() const { return bouge; } const uint8_t* portrait(int h) const; HICON icone = nullptr;
  static std::wstring nomDe(const std::wstring& chemin); static std::wstring large(const std::string& s);
private:
  Modele mod[PERSOS]; int habits[PERSOS]; int rang[3] = { -1, -1, -1 }; const Danse* d = nullptr; Panneau* pan = nullptr;
  double ta = 0, base = 0, reveil = 0, periode = 1 / 60., vsync = 0, vsyncT = 0, controle = 0, saleT = 0, vie = 0, perduT = 0; bool toutes = false, cachee = false, plein = false, session = false, ecran = true, secteur = true, couvert = false, sale = false, modale = false, bouge = false, actif = false, enImage = false;
  HWND maitre = nullptr, fondH = nullptr, bureauH = nullptr; HANDLE horloge = nullptr; UINT barre = 0; bool tray = false; std::atomic<bool> travail{ false }, arret{ false }, dialogue{ false }; std::atomic<int> avance{ 0 }; std::thread fil; Musique mienne; int essai = 0, nImages = 0; int nBord = 0, pleinN = 0; double essaiT = 0, essaiC = 0, tDessin = 0, tPose = 0;
  bool carte(); bool peluche(int k); void ordonne(); void image(double dt); double cadence() const; void prochaine(double c); void dessine(Simon& q, float dt); void pose(Simon& q, bool tout); void fenetres(); void ferme(Simon& q); void musique(); void arrete(); void suivante(); void verifie(); bool trouveFond(); void iconeBarre(bool oui); void bulle(const wchar_t* t); void menu(); void change() { sale = true; saleT = 0; } void dedans(Simon& q); void fixe(const Danse* q); float unite(const Simon& q) const; double facteur() const; void range(double cx, double y); void note(); void toile(Simon& q); bool repos() const; int lieu() const { return bouge && r.place == FOND ? DEVANT : r.place; }
  static LRESULT CALLBACK P_simon(HWND, UINT, WPARAM, LPARAM); static LRESULT CALLBACK P_maitre(HWND, UINT, WPARAM, LPARAM); LRESULT simon(Simon& q, UINT m, WPARAM w, LPARAM l); LRESULT recoit(UINT m, WPARAM w, LPARAM l);
};
extern Appli* A_; double maintenant(); std::pair<const uint8_t*, size_t> ressource(int id);
enum { R_ICONE = 1, R_PERSO0 = 101, R_DANSES = 120, R_PORTRAITS, R_SON_DEFAUT, R_SON0 = 130 }; // les peluches : R_PERSO0 + numéro ; les musiques : R_SON0 + numéro de la danse
enum { M_TRAY = WM_APP + 1, M_FICHIER, M_PRET, M_REVEILLE, M_QUITTE };
#define CLASSE_MAITRE L"SimonBureauMaitre"

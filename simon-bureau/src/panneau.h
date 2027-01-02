// Le panneau du clic droit : tout se règle ici. Il n'existe que tant qu'il est ouvert.
#pragma once
#include <windows.h>
#include <d2d1.h>
#include <dwrite.h>
#include <wrl/client.h>
#include <functional>
#include <map>
#include <string>
#include <vector>
class Appli;
class Panneau {
public:
  explicit Panneau(Appli& a) : A(a) {} ~Panneau(); void ouvre(POINT p); void devant(); void garde(); void fermeTout(); void rafraichit() { if (h) { InvalidateRect(h, nullptr, FALSE); } } bool touche(const MSG& m);
private:
  template <class T> using Com = Microsoft::WRL::ComPtr<T>; using R4 = D2D1_RECT_F; using Coul = D2D1_COLOR_F;
  struct Zone { int id; R4 r; std::function<void()> clic; std::function<void(float)> glisse; std::function<void(int)> fleche; };
  Appli& A; HWND h = nullptr; float ech = 1, larg = 352, haut = 0, maxi = 700, defile = 0, y = 0; int page = 0, survol = -1, prise = -1, focus = -1, nid = 0; bool clavier = false, mesure = false, tactile = false; std::vector<Zone> zones; POINT ancre = {};
  Com<ID2D1Factory> usine; Com<IDWriteFactory> plume; Com<ID2D1HwndRenderTarget> rt; Com<ID2D1SolidColorBrush> enc; Com<ID2D1StrokeStyle> fil, rond; Com<ID2D1Bitmap> tetes[9]; int quel = 0; /* le danseur dont on choisit la peluche */ std::map<int, Com<IDWriteTextFormat>> formats;
  static LRESULT CALLBACK P(HWND, UINT, WPARAM, LPARAM); LRESULT recoit(UINT, WPARAM, LPARAM); bool outils(); void peint(); void page0(); void page1(); void place(); int ici(float x, float y) const; void active(int id);
  ID2D1Brush* c(Coul k) { enc->SetColor(k); return enc.Get(); } void texte(const std::wstring& t, R4 r, float taille, int gras, Coul k, int al = 0); float largeur(const std::wstring& t, float taille, int gras); void boite(R4 r, float a, Coul k); void cadre(R4 r, float a, Coul k, float e = 1, bool couture = false); void trait(float x0, float y0, float x1, float y1, Coul k, float e);
  int zone(R4 r, std::function<void()> f); void contour(int id, R4 r, float a); void titre(const wchar_t* t); void bouton(R4 r, const std::wstring& t, bool choisi, std::function<void()> f, int al = 1); void segments(const std::vector<std::wstring>& v, int choisi, std::function<void(int)> f); void curseur(const wchar_t* nom, float v, const std::wstring& dit, std::function<void(float)> f, float pas); void bascule(const wchar_t* t, const wchar_t* sous, bool v, std::function<void()> f); void tete(int k, R4 r, float a); void icone(int genre, float cx, float cy, float r, Coul k);
  IDWriteTextFormat* format(float taille, int gras, int al);
};

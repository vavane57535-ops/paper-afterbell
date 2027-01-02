// Le dessin : Direct3D 11, une seule carte, une image transparente relue dans la mémoire pour être posée sur le bureau.
#pragma once
#include <d3d11.h>
#include <wrl/client.h>
#include <memory>
#include "corps.h"
template <class T> using Com = Microsoft::WRL::ComPtr<T>;

struct Cadre { int x = 0, y = 0, l = 0, h = 0; bool vide() const { return l <= 0 || h <= 0; } };
struct Plan { // ce que l'on demande pour une image
  float s = 24;              // pixels par unité de peluche
  float cx = 0, cy = 0;      // où tombe l'origine (entre ses pieds), en pixels dans la toile
  int L = 0, H = 0;          // la toile
  float tour = 0, ecrase = 0, ombre = 1, x = 0, y = 0, sol = 1; // rotation, écrasement, force de l'ombre, décalage en unités, et le sol (0 : elle est en l'air, dans la main)
};
constexpr int ANNEAU = 3;
struct Toile { Com<ID3D11Texture2D> relit[ANNEAU]; Cadre cadre[ANNEAU]; bool plein[ANNEAU] = {}; int L = 0, H = 0, n = 0; }; // l'anneau d'images d'une peluche : on lit la précédente pendant que la carte dessine la suivante

class Rendu {
public:
  bool ouvre(bool logiciel = false); void ferme(); bool perdu() const { return mort; } bool vivant() const { return !!dev; } const wchar_t* carte() const { return nom; } bool logiciel() const { return lent; }
  int habille(const Modele& m, const uint8_t* visage); // envoie une peluche à la carte, rend son numéro
  void dessine(const Corps& c, int habit, const Plan& p, Toile& t);      // dessine, puis lance la copie vers la mémoire
  bool lit(Toile& t, bool tout, const uint8_t*& px, int& pas, Cadre& c);  // « tout » : attendre l'image que l'on vient de dessiner, sinon la précédente
  void rend(Toile& t); void pousse() { if (ctx) ctx->Flush(); }
private:
  struct Habit { Com<ID3D11Buffer> som, faces; Com<ID3D11ShaderResourceView> vis; UINT n = 0, np = 0; struct Boite { V3 a, b; bool plein = false; }; std::vector<Boite> boites; };
  std::vector<Habit> habits; Com<ID3D11Device> dev; Com<ID3D11DeviceContext> ctx; Com<ID3D11VertexShader> vs, vso; Com<ID3D11PixelShader> psc, psp, pso; Com<ID3D11InputLayout> forme; Com<ID3D11Buffer> cVue, cOs, cLui, cTache; Com<ID3D11RasterizerState> ras, plat; Com<ID3D11DepthStencilState> prof, sans; Com<ID3D11BlendState> fondu; Com<ID3D11SamplerState> net, boucle; Com<ID3D11ShaderResourceView> grain;
  Com<ID3D11Texture2D> cible, lisse, zbuf; Com<ID3D11RenderTargetView> vueC; Com<ID3D11DepthStencilView> vueZ; int TL = 0, TH = 0, lu = -1; UINT ech = 0, echMax = 4; bool mort = false, lent = false; wchar_t nom[128] = L"";
  bool toile(int L, int H); void remplit(ID3D11Buffer* b, const void* d, size_t n); bool ok(HRESULT h) { if (h == DXGI_ERROR_DEVICE_REMOVED || h == DXGI_ERROR_DEVICE_RESET || h == DXGI_ERROR_DEVICE_HUNG) mort = true; return SUCCEEDED(h); }
};

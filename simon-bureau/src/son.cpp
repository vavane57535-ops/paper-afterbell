#include <windows.h>
#include <mfapi.h>
#include <mfidl.h>
#include <mfreadwrite.h>
#include <shlobj.h>
#include <wrl/client.h>
#include <cmath>
#include <algorithm>
#define STB_VORBIS_HEADER_ONLY
#include "tiers/stb_vorbis.c"
#define MA_NO_ENCODING
#define MA_NO_GENERATION
#define MA_NO_RESOURCE_MANAGER
#define MA_NO_NODE_GRAPH
#define MA_NO_ENGINE
#define MA_ENABLE_ONLY_SPECIFIC_BACKENDS
#define MA_ENABLE_WASAPI
#define MA_ENABLE_DSOUND
#define MINIAUDIO_IMPLEMENTATION
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wall"
#pragma GCC diagnostic ignored "-Wextra"
#include "tiers/miniaudio.h"
#undef STB_VORBIS_HEADER_ONLY
#include "tiers/stb_vorbis.c"
#pragma GCC diagnostic pop
#undef L
#undef R
#undef C
#include "son.h"
constexpr int SR = 44100; using Microsoft::WRL::ComPtr;

Morceau::~Morceau() { if (vue) UnmapViewOfFile(vue); if (fichier) CloseHandle((HANDLE)fichier); }
double Morceau::battement(double s) const {
  if (temps.size() < 2) return s * bpm / 60; auto i = std::upper_bound(temps.begin(), temps.end(), (float)s); size_t k = i - temps.begin(); if (k == 0) return (s - temps[0]) / (temps[1] - temps[0]); if (k >= temps.size()) k = temps.size() - 1; return (double)(k - 1) + (s - temps[k - 1]) / (temps[k] - temps[k - 1]);
}
static void regle(Morceau& m, const Tempo& T) { m.temps = T.temps; m.bpm = T.bpm; m.reprise = T.temps.empty() ? 0 : T.temps[0]; m.tempsReprise = 0; m.fin = T.fin > m.reprise + 1 ? T.fin : (double)m.n / SR; m.tempsFin = (int)std::lround(m.battement(m.fin)); if (m.tempsFin < 1) m.tempsFin = 1; }
static float mesure(const int16_t* p, size_t n) { double e = 0; int pic = 1; size_t k = 0; for (size_t i = 0; i < n * 2; i += 3, k++) { int v = std::abs((int)p[i]); pic = std::max(pic, v); e += (double)v * v; } double r = std::sqrt(e / std::max<size_t>(1, k)) / 32768; return (float)std::min({ .17 / (r + 1e-6), 32000. / pic, 6. }); } // toutes les musiques sortent au même niveau

Musique ouvreIntegree(const uint8_t* d, size_t n, const wchar_t* titre, double bpm, double debut, int reprise, int total) {
  ma_decoder_config c = ma_decoder_config_init(ma_format_s16, 2, SR); ma_decoder q; if (ma_decoder_init_memory(d, n, &c, &q) != MA_SUCCESS) return nullptr; auto m = std::make_shared<Morceau>(); m->titre = titre; std::vector<int16_t> b(SR * 2); ma_uint64 lu; while (ma_decoder_read_pcm_frames(&q, b.data(), SR, &lu) == MA_SUCCESS && lu) m->memoire.insert(m->memoire.end(), b.begin(), b.begin() + lu * 2); ma_decoder_uninit(&q); m->memoire.shrink_to_fit(); m->n = m->memoire.size() / 2; m->pcm = m->memoire.data(); if (m->n < SR) return nullptr; m->gain = mesure(m->pcm, m->n);
  double p = 60 / bpm; m->bpm = (float)bpm; for (double t = debut; t < (double)m->n / SR + p; t += p) m->temps.push_back((float)t); m->tempsReprise = reprise; m->tempsFin = total; m->reprise = debut + reprise * p; m->fin = std::min(debut + total * p, (double)m->n / SR); return m;
}

// ── les musiques du joueur : décodées une fois, gardées dans un fichier que Windows charge petit bout par petit bout
struct Entete { char m[8]; uint64_t taille, date; uint32_t n, nt; float gain, bpm, reprise, fin; int32_t finT, sur; }; static const char MARQUE[8] = { 'S', 'I', 'M', 'O', 'N', 'P', '0', '2' };
static std::wstring dossier() { PWSTR p; std::wstring s; if (SUCCEEDED(SHGetKnownFolderPath(FOLDERID_LocalAppData, 0, nullptr, &p))) { s = p; CoTaskMemFree(p); s += L"\\Simon"; CreateDirectoryW(s.c_str(), nullptr); s += L"\\musiques"; CreateDirectoryW(s.c_str(), nullptr); } return s; }
static std::wstring nomDe(const std::wstring& c) { size_t a = c.find_last_of(L"\\/"), b = c.find_last_of(L'.'); a = a == c.npos ? 0 : a + 1; return c.substr(a, b == c.npos || b < a ? c.npos : b - a); }
static uint64_t empreinte(const std::wstring& c) { uint64_t h = 1469598103934665603ull; for (wchar_t k : c) { h ^= (uint64_t)towlower(k); h *= 1099511628211ull; } return h; }
static Musique relit(const std::wstring& f, const std::wstring& chemin, uint64_t taille, uint64_t date) {
  HANDLE h = CreateFileW(f.c_str(), GENERIC_READ | FILE_WRITE_ATTRIBUTES, FILE_SHARE_READ | FILE_SHARE_DELETE, nullptr, OPEN_EXISTING, 0, nullptr); if (h == INVALID_HANDLE_VALUE) return nullptr; Entete e; DWORD lu; LARGE_INTEGER t; if (!ReadFile(h, &e, sizeof e, &lu, nullptr) || lu != sizeof e || memcmp(e.m, MARQUE, 8) || e.taille != taille || e.date != date || !GetFileSizeEx(h, &t) || (uint64_t)t.QuadPart != sizeof e + e.nt * 4ull + e.n * 4ull) { CloseHandle(h); return nullptr; }
  FILETIME ft; GetSystemTimeAsFileTime(&ft); SetFileTime(h, nullptr, nullptr, &ft); auto m = std::make_shared<Morceau>(); m->temps.resize(e.nt); ReadFile(h, m->temps.data(), e.nt * 4, &lu, nullptr); HANDLE k = CreateFileMappingW(h, nullptr, PAGE_READONLY, 0, 0, nullptr); CloseHandle(h); if (!k) return nullptr; m->fichier = k; m->vue = MapViewOfFile(k, FILE_MAP_READ, 0, 0, 0); if (!m->vue) return nullptr; m->pcm = (const int16_t*)((const char*)m->vue + sizeof e + e.nt * 4); m->n = e.n; m->gain = e.gain; m->bpm = e.bpm; m->reprise = e.reprise; m->fin = e.fin; m->tempsFin = e.finT; m->chemin = chemin; m->titre = nomDe(chemin); return m;
}
static void menage(const std::wstring& d, const std::wstring& garde) { // on garde les huit dernières
  std::vector<std::pair<uint64_t, std::wstring>> v; WIN32_FIND_DATAW f; HANDLE h = FindFirstFileW((d + L"\\*.pcm").c_str(), &f); if (h == INVALID_HANDLE_VALUE) return; do v.push_back({ ((uint64_t)f.ftLastWriteTime.dwHighDateTime << 32) | f.ftLastWriteTime.dwLowDateTime, d + L"\\" + f.cFileName }); while (FindNextFileW(h, &f)); FindClose(h); std::sort(v.rbegin(), v.rend()); for (size_t i = 8; i < v.size(); i++) if (v[i].second != garde) DeleteFileW(v[i].second.c_str());
}
static bool parWindows(const std::wstring& c, std::vector<int16_t>& o, std::atomic<bool>& arret, std::atomic<int>& avance) { // mp4, m4a, wma, aac, et le son des vidéos
  HMODULE a = LoadLibraryW(L"mfplat.dll"), b = LoadLibraryW(L"mfreadwrite.dll"); if (!a || !b) return false; auto st = (HRESULT(WINAPI*)(ULONG, DWORD))(void*)GetProcAddress(a, "MFStartup"); auto fi = (HRESULT(WINAPI*)())(void*)GetProcAddress(a, "MFShutdown"); auto ty = (HRESULT(WINAPI*)(IMFMediaType**))(void*)GetProcAddress(a, "MFCreateMediaType"); auto li = (HRESULT(WINAPI*)(LPCWSTR, IMFAttributes*, IMFSourceReader**))(void*)GetProcAddress(b, "MFCreateSourceReaderFromURL"); if (!st || !fi || !ty || !li || FAILED(st(MF_VERSION, MFSTARTUP_LITE))) return false; bool ok = false;
  { ComPtr<IMFSourceReader> r; ComPtr<IMFMediaType> t; const DWORD AU = (DWORD)MF_SOURCE_READER_FIRST_AUDIO_STREAM; if (SUCCEEDED(li(c.c_str(), nullptr, &r)) && SUCCEEDED(ty(&t))) { r->SetStreamSelection((DWORD)MF_SOURCE_READER_ALL_STREAMS, FALSE); r->SetStreamSelection(AU, TRUE); t->SetGUID(MF_MT_MAJOR_TYPE, MFMediaType_Audio); t->SetGUID(MF_MT_SUBTYPE, MFAudioFormat_PCM); t->SetUINT32(MF_MT_AUDIO_BITS_PER_SAMPLE, 16); t->SetUINT32(MF_MT_AUDIO_NUM_CHANNELS, 2); t->SetUINT32(MF_MT_AUDIO_SAMPLES_PER_SECOND, SR); t->SetUINT32(MF_MT_AUDIO_BLOCK_ALIGNMENT, 4); t->SetUINT32(MF_MT_AUDIO_AVG_BYTES_PER_SECOND, SR * 4);
      UINT32 sr = SR, ch = 2; HRESULT h = r->SetCurrentMediaType(AU, nullptr, t.Get()); if (FAILED(h)) { ComPtr<IMFMediaType> s; ty(&s); s->SetGUID(MF_MT_MAJOR_TYPE, MFMediaType_Audio); s->SetGUID(MF_MT_SUBTYPE, MFAudioFormat_PCM); s->SetUINT32(MF_MT_AUDIO_BITS_PER_SAMPLE, 16); h = r->SetCurrentMediaType(AU, nullptr, s.Get()); ComPtr<IMFMediaType> v; if (SUCCEEDED(h) && SUCCEEDED(r->GetCurrentMediaType(AU, &v))) { v->GetUINT32(MF_MT_AUDIO_SAMPLES_PER_SECOND, &sr); v->GetUINT32(MF_MT_AUDIO_NUM_CHANNELS, &ch); } }
      if (SUCCEEDED(h) && ch && sr) { std::vector<int16_t> brut; for (;;) { if (arret) break; DWORD fl = 0; LONGLONG ts; ComPtr<IMFSample> s; if (FAILED(r->ReadSample(AU, 0, nullptr, &fl, &ts, &s)) || (fl & MF_SOURCE_READERF_ENDOFSTREAM)) break; if (!s) continue; ComPtr<IMFMediaBuffer> q; BYTE* p; DWORD n; if (SUCCEEDED(s->ConvertToContiguousBuffer(&q)) && SUCCEEDED(q->Lock(&p, nullptr, &n))) { brut.insert(brut.end(), (int16_t*)p, (int16_t*)(p + n / 2 * 2)); q->Unlock(); } avance = (int)(brut.size() / ch / sr); if (brut.size() / ch > (size_t)sr * 900) break; }
        if (ch == 2 && sr == SR) o.swap(brut); else if (!brut.empty()) { ma_data_converter_config k = ma_data_converter_config_init(ma_format_s16, ma_format_s16, ch, 2, sr, SR); ma_data_converter v; if (ma_data_converter_init(&k, nullptr, &v) == MA_SUCCESS) { ma_uint64 e = brut.size() / ch, f = (ma_uint64)((double)e * SR / sr) + 64; o.resize(f * 2); ma_data_converter_process_pcm_frames(&v, brut.data(), &e, o.data(), &f); o.resize(f * 2); ma_data_converter_uninit(&v, nullptr); } } ok = !o.empty() && !arret; } } }
  fi(); return ok;
}
Musique ouvreFichier(const std::wstring& c, std::wstring& err, std::atomic<bool>& arret, std::atomic<int>& avance) {
  WIN32_FILE_ATTRIBUTE_DATA a; if (!GetFileAttributesExW(c.c_str(), GetFileExInfoStandard, &a) || (a.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY)) { err = L"Ce fichier n’est plus là."; return nullptr; } uint64_t ta = ((uint64_t)a.nFileSizeHigh << 32) | a.nFileSizeLow, da = ((uint64_t)a.ftLastWriteTime.dwHighDateTime << 32) | a.ftLastWriteTime.dwLowDateTime; std::wstring d = dossier(); wchar_t h[32]; swprintf(h, 32, L"\\%016llx.pcm", (unsigned long long)empreinte(c)); std::wstring f = d + h; if (auto m = relit(f, c, ta, da)) return m;
  std::vector<int16_t> x; ma_decoder_config k = ma_decoder_config_init(ma_format_s16, 2, SR); ma_decoder q; if (ma_decoder_init_file_w(c.c_str(), &k, &q) == MA_SUCCESS) { std::vector<int16_t> b(SR * 2); ma_uint64 lu; while (!arret && ma_decoder_read_pcm_frames(&q, b.data(), SR, &lu) == MA_SUCCESS && lu) { x.insert(x.end(), b.begin(), b.begin() + lu * 2); avance = (int)(x.size() / 2 / SR); if (x.size() > (size_t)SR * 2 * 900) break; } ma_decoder_uninit(&q); } // un quart d'heure au plus
  if (x.size() < SR && !arret) { x.clear(); parWindows(c, x, arret, avance); } if (arret) return nullptr; if (x.size() < SR * 2) { err = x.empty() ? L"Je n’arrive pas à lire ce fichier. Essaie un mp3, un wav, un m4a ou un mp4." : L"Ce morceau est trop court (il faut au moins une seconde)."; return nullptr; }
  size_t n = x.size() / 2; std::vector<float> mono(n); float pic = 0; for (size_t i = 0; i < n; i++) { mono[i] = (x[2 * i] + x[2 * i + 1]) / 65536.f; pic = std::max(pic, std::fabs(mono[i])); } if (pic < .004f) { err = L"Ce fichier est muet."; return nullptr; } size_t z = 0; while (z < n && std::fabs(mono[z]) < .003f) z++; z = z > SR / 20 ? z - SR / 20 : 0; Tempo T = trouveTempo(mono.data() + z, n - z, SR); float s = (float)z / SR; for (float& t : T.temps) t += s; T.fin += s; mono = {};
  auto m = std::make_shared<Morceau>(); m->n = n; m->pcm = x.data(); m->gain = mesure(m->pcm, n); regle(*m, T); m->chemin = c; m->titre = nomDe(c);
  Entete e = {}; memcpy(e.m, MARQUE, 8); e.taille = ta; e.date = da; e.n = (uint32_t)n; e.nt = (uint32_t)m->temps.size(); e.gain = m->gain; e.bpm = m->bpm; e.reprise = (float)m->reprise; e.fin = (float)m->fin; e.finT = m->tempsFin; e.sur = T.sur; std::wstring tmp = f + L".tmp"; bool ecrit = false; HANDLE o = CreateFileW(tmp.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_ALWAYS, 0, nullptr); if (o != INVALID_HANDLE_VALUE) { DWORD w; ecrit = WriteFile(o, &e, sizeof e, &w, nullptr) && WriteFile(o, m->temps.data(), e.nt * 4, &w, nullptr) && WriteFile(o, x.data(), (DWORD)(n * 4), &w, nullptr) && w == n * 4; CloseHandle(o); }
  if (ecrit && MoveFileExW(tmp.c_str(), f.c_str(), MOVEFILE_REPLACE_EXISTING)) { if (auto r = relit(f, c, ta, da)) { menage(d, f); return r; } } else DeleteFileW(tmp.c_str()); m->memoire.swap(x); m->pcm = m->memoire.data(); return m; // disque plein : elle reste en mémoire
}

// ── la lecture
static void rappel(ma_device* d, void* o, const void*, ma_uint32 n) { ((Son*)d->pUserData)->remplit((float*)o, n); }
static long long qpc() { LARGE_INTEGER t; QueryPerformanceCounter(&t); return t.QuadPart; } static double qpf() { static double f = [] { LARGE_INTEGER t; QueryPerformanceFrequency(&t); return (double)t.QuadPart; }(); return f; }
Son::~Son() { ferme(); }
bool Son::ouvre() {
  if (dev) return true; unsigned long long t = GetTickCount64(); if (essai && t - essai < 3000) return false; essai = t; dev = new ma_device; ma_device_config c = ma_device_config_init(ma_device_type_playback); c.playback.format = ma_format_f32; c.playback.channels = 2; c.sampleRate = SR; c.dataCallback = rappel; c.pUserData = this; c.periodSizeInMilliseconds = 30; c.periods = 3; c.performanceProfile = ma_performance_profile_conservative; c.noPreSilencedOutputBuffer = MA_TRUE; c.wasapi.noAutoConvertSRC = MA_TRUE; // de grands blocs : la carte son ne réveille le processeur que trente fois par seconde
  if (ma_device_init(nullptr, &c, dev) != MA_SUCCESS) { delete dev; dev = nullptr; sourd = true; return false; } sourd = false; latence = (double)dev->playback.internalPeriodSizeInFrames * dev->playback.internalPeriods / std::max<ma_uint32>(1, dev->playback.internalSampleRate) * .66 + .008; if (ma_device_start(dev) != MA_SUCCESS) { ferme(); sourd = true; return false; } return true;
}
void Son::ferme() { if (dev) { ma_device_uninit(dev); delete dev; dev = nullptr; } }
void Son::joue(Musique q, bool debut) { { std::lock_guard<std::mutex> l(cle); if (q == m && !debut) return; if (m && !stop) { avant = m; posAvant = (double)pos; fondu = 0; } m = q; pos = 0; tours = 0; if (m && !m->deLaDanse) pos = (size_t)(std::max(0., m->reprise - .02) * SR); if (m && m->deLaDanse) pos = (size_t)(std::max(0., (double)(m->temps.empty() ? 0 : m->temps[0]) - .02) * SR); hPos = (double)pos / SR; hT = qpc(); hTours = 0; } }
void Son::pause(bool p) { if (!p && !dev) ouvre(); if (!p && stop) { std::lock_guard<std::mutex> l(cle); hT = qpc(); } stop = p; }
void Son::entretien() { unsigned long long t = GetTickCount64(); if (!stop) { calme = 0; if (dev && ma_device_get_state(dev) == ma_device_state_stopped && ma_device_start(dev) != MA_SUCCESS) ferme(); if (!dev) ouvre(); } else if (!calme) calme = t; else if (t - calme > 2000 && dev) ferme(); } // en pause, la carte son est rendue : rien ne tourne
void Son::remplit(float* o, unsigned n) {
  std::lock_guard<std::mutex> l(cle); long long h = qpc(); float v = vol; v = v * v; const float pas = 1.f / (SR * .03f), pv = 1.f / (SR * .02f); if (!m || (stop && niveau <= 0)) { std::fill(o, o + 2 * n, 0.f); return; } size_t A = (size_t)(m->reprise * SR), B = std::min((size_t)(m->fin * SR), m->n); const size_t F = SR / 12; if (B <= A + F * 2) { A = 0; B = m->n; }
  for (unsigned i = 0; i < n; i++) {
    niveau = stop ? std::max(0.f, niveau - pas) : std::min(1.f, niveau + pas); vu += (v - vu) * std::min(1.f, pv); float g = m->gain * vu * niveau / 32768, l_ = 0, r_ = 0; if (pos < m->n) { l_ = m->pcm[2 * pos] * g; r_ = m->pcm[2 * pos + 1] * g; }
    if (tours && pos >= A && pos < A + F) { size_t q = B + (pos - A); float k = (float)(pos - A) / F; if (q < m->n) { float e = std::cos(k * 1.5708f), f = std::sin(k * 1.5708f); if (A == 0 || pos - A < 400) f = std::min(1.f, f + .0f); l_ = l_ * std::max(f, std::min(1.f, k * 12)) + m->pcm[2 * q] * g * e; r_ = r_ * std::max(f, std::min(1.f, k * 12)) + m->pcm[2 * q + 1] * g * e; } else { float f = std::min(1.f, (pos - A) / 200.f); l_ *= f; r_ *= f; } } // la fin résonne sous le début : pas de coupure
    if (avant) { size_t q = (size_t)posAvant; float e = 1 - fondu, j = avant->gain * vu * niveau / 32768; if (q < avant->n) { l_ = l_ * fondu + avant->pcm[2 * q] * j * e; r_ = r_ * fondu + avant->pcm[2 * q + 1] * j * e; } posAvant++; fondu += 1.f / (SR * .12f); if (fondu >= 1) { fondu = 1; avant.reset(); } }
    o[2 * i] = l_ / (1 + std::max(0.f, std::fabs(l_) - .9f)); o[2 * i + 1] = r_ / (1 + std::max(0.f, std::fabs(r_) - .9f)); if (!stop || niveau > 0) { if (++pos >= B) { pos = A; tours++; } } }
  hPos = (double)pos / SR; hT = h; hTours = tours;
}
bool Son::battement(double& b) {
  std::lock_guard<std::mutex> l(cle); if (!m || stop || !dev) return false; double s = hPos + std::min(.25, (qpc() - hT) / qpf()) - latence; long long t = hTours; double A = m->reprise, D = m->fin - m->reprise; if (D <= 0) return false; if (s >= m->fin) { s -= D; t++; } if (t > 0 && s < A) { s += D; t--; } b = m->battement(s) + (double)t * (m->tempsFin - m->tempsReprise); return true;
}

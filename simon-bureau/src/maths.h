// Petits outils de calcul : vecteurs, quaternions, matrices.
#pragma once
#include <cmath>
#include <algorithm>
constexpr float PI = 3.14159265358979f;
inline float lim(float x, float a = 0, float b = 1) { return x < a ? a : x > b ? b : x; }
inline float mele(float a, float b, float k) { return a + (b - a) * k; }
inline float doux(float x) { x = lim(x); return x * x * x * (x * (x * 6 - 15) + 10); }
inline double modulo(double a, double n) { a = std::fmod(a, n); return a < 0 ? a + n : a; }
struct V3 { float x = 0, y = 0, z = 0;
  V3 operator+(V3 b) const { return { x + b.x, y + b.y, z + b.z }; } V3 operator-(V3 b) const { return { x - b.x, y - b.y, z - b.z }; } V3 operator*(float k) const { return { x * k, y * k, z * k }; } V3 operator-() const { return { -x, -y, -z }; }
  V3& operator+=(V3 b) { x += b.x; y += b.y; z += b.z; return *this; } V3& operator-=(V3 b) { x -= b.x; y -= b.y; z -= b.z; return *this; } V3& operator*=(float k) { x *= k; y *= k; z *= k; return *this; } };
inline float point(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V3 croix(V3 a, V3 b) { return { a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x }; }
inline float longueur(V3 a) { return std::sqrt(point(a, a)); }
inline V3 norme(V3 a) { float l = longueur(a); return l > 1e-9f ? a * (1 / l) : V3{ 0, 1, 0 }; }
inline V3 mele(V3 a, V3 b, float k) { return a + (b - a) * k; }
struct Q4 { float x = 0, y = 0, z = 0, w = 1;
  Q4 operator*(Q4 b) const { return { w * b.x + x * b.w + y * b.z - z * b.y, w * b.y - x * b.z + y * b.w + z * b.x, w * b.z + x * b.y - y * b.x + z * b.w, w * b.w - x * b.x - y * b.y - z * b.z }; }
  Q4 inv() const { return { -x, -y, -z, w }; }
  V3 operator*(V3 v) const { V3 u{ x, y, z }, t = croix(u, v) * 2; return v + t * w + croix(u, t); } };
inline Q4 norme(Q4 q) { float l = 1 / std::sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w); return { q.x * l, q.y * l, q.z * l, q.w * l }; }
inline Q4 axe(V3 a, float t) { float s = std::sin(t / 2); return { a.x * s, a.y * s, a.z * s, std::cos(t / 2) }; }
inline Q4 angles(float x, float y, float z) { return axe({ 0, 1, 0 }, y) * axe({ 1, 0, 0 }, x) * axe({ 0, 0, 1 }, z); } // lacet, puis tangage, puis roulis
inline Q4 entre(V3 a, V3 b) { float d = point(a, b) + 1; if (d < 1e-6f) { V3 n = std::fabs(a.x) > std::fabs(a.z) ? V3{ -a.y, a.x, 0 } : V3{ 0, -a.z, a.y }; return norme(Q4{ n.x, n.y, n.z, 0 }); } V3 n = croix(a, b); return norme(Q4{ n.x, n.y, n.z, d }); }
inline Q4 mele(Q4 a, Q4 b, float k) { float d = a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w, s = d < 0 ? -1.f : 1.f; d *= s; float p = 1 - k, q = k; if (d < .9995f) { float t = std::acos(d), n = 1 / std::sin(t); p = std::sin(p * t) * n; q = std::sin(q * t) * n; } q *= s; return norme(Q4{ a.x * p + b.x * q, a.y * p + b.y * q, a.z * p + b.z * q, a.w * p + b.w * q }); }
struct M4 { float m[16]; }; // rangée par rangée, vecteurs en colonne
inline M4 operator*(const M4& a, const M4& b) { M4 r; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) { float s = 0; for (int k = 0; k < 4; k++) s += a.m[i * 4 + k] * b.m[k * 4 + j]; r.m[i * 4 + j] = s; } return r; }

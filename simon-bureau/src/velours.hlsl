// Le velours de la peluche : un corps, puis quelques coques de poils très courts. Éclairage de studio, doux, sans aucune autre lumière à calculer.
cbuffer Vue : register(b0) { float4x4 vp; float4 oeil; float4 cle, ciel, sol, duvetC; float4 reg; };            // reg : longueur du poil, nombre de coques, gamma, points par pixel
cbuffer Os : register(b1) { float4 os[3 * 128]; };
cbuffer Lui : register(b2) { float4 mil, ech; float4 reglage; };                                                   // place, tour ; écrasement ; x : coque en cours (0 = le corps), y : le sol existe (0 quand on la tient en l'air)
Texture2D visage : register(t0); Texture3D<float> grain : register(t1); SamplerState net : register(s0), boucle : register(s1);
struct E { float3 p : POSITION; float4 n : NORMAL; float4 c : COLOR; float4 m : MATIERE; uint4 o : OS; float4 w : POIDS; uint i : SV_InstanceID; };
struct S { float4 pos : SV_Position; float3 n : NORMAL; float3 mo : MONDE; float3 loc : LOCAL; float4 c : COLOR; float2 m : MATIERE; nointerpolation float k : COQUE; };
S VS(E e) {
  S s; float4 a = 0, b = 0, c = 0; [unroll] for (int j = 0; j < 4; j++) { uint q = e.o[j] * 3; a += os[q] * e.w[j]; b += os[q + 1] * e.w[j]; c += os[q + 2] * e.w[j]; }
  float4 P = float4(e.p, 1); float3 p = float3(dot(a, P), dot(b, P), dot(c, P)), n = float3(dot(a.xyz, e.n.xyz), dot(b.xyz, e.n.xyz), dot(c.xyz, e.n.xyz)); p *= ech.xyz; n = normalize(n / ech.xyz + float3(0, 1e-6, 0));
  float2 t = float2(cos(mil.w), sin(mil.w)); p = float3(p.x * t.x + p.z * t.y, p.y, -p.x * t.y + p.z * t.x) + mil.xyz; n = float3(n.x * t.x + n.z * t.y, n.y, -n.x * t.y + n.z * t.x);
  if (p.y < .12) p.y = lerp(p.y, .12 * exp((p.y - .12) / .12), reglage.y);                                            // ce qui traîne se couche par terre, rien ne passe dessous
  float k = reglage.x > 0 ? (e.i + 1) / reg.y : 0; p += (n * k + float3(0, -.35, 0) * k * k) * reg.x * e.m.x; s.pos = mul(vp, float4(p, 1)); s.n = n; s.mo = p; s.loc = e.p; s.c = e.c; s.m = e.m.xy; s.k = k; return s;
}
float nz(float3 x) { return grain.Sample(boucle, x / 32.); }
struct R { float4 c : SV_Target; uint q : SV_Coverage; };
float3 eclaire(float3 a, float3 N, float3 mo, float ao, float fil) {
  float3 V = normalize(oeil.xyz - mo); float om = lerp(.20, 1., smoothstep(.02, .80, ao)), ras = pow(1 - saturate(dot(N, V)), 2.6); float h = .5 + .5 * N.y, d = smoothstep(-.45, 1., dot(N, cle.xyz));
  float3 l = lerp(sol.rgb, ciel.rgb, h) * om + cle.w * d * lerp(.5, 1., om); return a * l + (a * .8 + .03) * duvetC.rgb * ras * (.45 + .55 * h) * om * (1 - fil * .6);
}
R fait(S s, bool coque) {
  R r; r.q = 0xffffffff; float px = length(fwidth(s.loc)), o = max(0., log2(px * 1.5 / .024)), o0 = floor(o), e0 = 1. / (.024 * exp2(o0)), f = lerp(nz(s.loc * e0), nz(s.loc * e0 * .5), frac(o)); // jamais de fibre plus fine qu'un pixel : pas de fourmillement
  if (coque) { float q = saturate((f - .22 - s.k * .42) * 3.5 + .5); uint n = (uint)(q * reg.w + .5); if (n == 0) discard; r.q = (1u << n) - 1u; }
  float3 a = pow(abs(s.c.rgb), 2.2), N = normalize(s.n); float fil = 0;
  float2 q = float2((s.loc.x + 2.7) / 5.4, 1 - (s.loc.y - 6.08) / 4.05);
  if (s.m.y > .5 && s.loc.z > 0 && q.y > 0) { float4 t = visage.SampleLevel(net, q, max(0, log2(px * 80))); if (t.a > .02) { a = lerp(a, pow(abs(t.rgb / max(t.a, .01)), 2.2), t.a); fil = t.a; } if (coque && fil > .35 && s.k > .3) discard; }
  float3 b = float3(nz(s.loc * 1.1 + 7), nz(s.loc * 1.1 + 15), nz(s.loc * 1.1 + 23)) - .5; N = normalize(N + b * .12); a *= lerp(1., .92 + .16 * f, .8 * (1 - fil * .8)) * (1 + (nz(s.loc * 1.7) - .5) * .07); if (fil > .3) a *= 1 + .14 * sin((s.loc.x + s.loc.y * .8) * 95) * (1 - smoothstep(.006, .02, px)); if (coque) a *= lerp(.90, 1.10, s.k);
  float3 c = eclaire(a, N, s.mo, s.c.a, fil); c = c * (1 + c * .10) / (1 + c * .35); r.c = float4(pow(saturate(c), 1 / reg.z), 1); return r;
}
R PSCorps(S s) { return fait(s, false); }
R PSPoil(S s) { return fait(s, true); }
// l'ombre au sol : une tache douce sous chaque pied et sous les hanches
struct O { float4 pos : SV_Position; float2 q : Q; float f : F; };
cbuffer Taches : register(b1) { float4 tache[32]; };                                                              // x, z, rayon, force
O VSOmbre(uint v : SV_VertexID, uint i : SV_InstanceID) { O o; float2 q = float2(v & 1, v >> 1) * 2 - 1; float4 t = tache[i]; o.q = q; o.f = t.w; o.pos = mul(vp, float4(t.x + q.x * t.z, .02, t.y + q.y * t.z * .62, 1)); return o; }
float4 PSOmbre(O o) : SV_Target { float d = saturate(1 - dot(o.q, o.q)); return float4(0, 0, 0, d * d * o.f); }

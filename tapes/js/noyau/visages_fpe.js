// Retouches des visages : mêmes têtes, mais une bouche assez grande pour parler et des traits qui bougent. Clé : « trait peau » du modèle.
const suit = (G, h) => { const t = G.oeil.trace = { ...G.oeil.trace }; t.masque = t.masque.map(q => ({ ...q, h })); return t; };
export const RETOUCHES = {
  // Daniel : l'œil droit reste fermé, toujours
  '#0d090d #b3978d': { bouche: { x: -.01, y: .885, l: .062, t: .015, trace: null, hm: .085 }, sourcil: { y: .03, l: .85, t: .026 }, base: { c: .35, w: 1 } },
  '#2c1650 #ab8ae4': { bouche: { x: -.03, y: .775, l: .165, t: .03, hm: .14, monte: .55 }, fait: G => { G.marques = G.marques.map((m, i) => i > 2 && i < 7 ? { ...m, souc: [.52, .30] } : m); } },
  '#221935 #ddd0f0': { bouche: { l: .14, t: .02, hm: .15 }, fait: G => { suit(G, .9); } },
  '#33293b #f8f7f0': { bouche: { x: .02, y: .885, l: .075, t: .016, hm: .09 } },
  '#17111f #e4dfe4': { bouche: { l: .1, t: .018, hm: .12 }, sourcil: { y: .028, l: .7, t: .024 } },
  '#1a1424 #d2b0b0': { bouche: { x: -.05, y: .85, l: .07, t: .02, hm: .11 }, base: { c: 0, w: 1, dx: 0 }, sourcil: { y: .04, l: .8, t: .022 } },
  // Alice : la bouche ne se voit que quand elle sourit ou qu'elle parle
  '#f37485 #ffc3b0': { bouche: { non: 0, x: -.02, y: .85, l: .11, t: .012, fond: '#3a0f18', dents: '#ffe6dc', dent: 1, hm: .09 }, trait: '#5a2430', fait: G => { G.oeil = { ...G.oeil, trait: '#f37485' }; } },
};

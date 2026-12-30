// La forme d’attaque de Fen : la pose et les morceaux qui n’existent que là (lame, gueule, grosse patte).
import * as THREE from 'three';
const Vf = (x, y, z) => new THREE.Vector3(x, y, z).normalize(), Qf = () => new THREE.Quaternion(), base3 = (d, o) => new THREE.Matrix4().makeBasis(d, o, new THREE.Vector3().crossVectors(d, o));
const BRAS = Object.fromEntries([['G', 1], ['D', -1]].map(([c, s]) => { const i = base3(Vf(s * .656, -.755, 0), Vf(s * .755, .656, 0)).invert(); return [c, (d, z) => { const D = Vf(...d), O = new THREE.Vector3().crossVectors(D, Vf(...z)).multiplyScalar(-s).normalize(); return Qf().setFromRotationMatrix(base3(D, O).multiply(i)); }]; }));
const tour = (x, y, z) => Qf().setFromEuler(new THREE.Euler(x, y, z, 'YXZ'));
// pose du dessin, dans le repère du personnage : buste tordu, tête penchée, un bras qui porte la lame, l'autre tendu de côté, coude cassé
const POSE = [['colonne', tour(.30, -.10, .22)], ['torse', tour(.38, -.22, .40)], ['cou', tour(.20, -.20, .40)], ['tete', tour(.10, -.16, .36)], ['bras_D', BRAS.D([-.40, -.90, .16], [0, .1, 1])], ['epaule_G', tour(.2, -.1, .42)], ['bras_G', BRAS.G([.985, -.10, .14], [-.12, 0, 1])], ['avant_G', BRAS.G([.10, -.98, .16], [-.1, .16, 1])]];
export const formeFen = (N, k, lame = k) => {
  const P = N.perso, o = P.os, e = (n, v) => o.get(n)?.scale.setScalar(v ? 1 : .001), F = N.formeF ||= { k: 0, b: 0 }, R = Qf(), a = Qf(), t = Qf(); F.vk = k ? 1 : 0; F.vb = lame ? 1 : 0;
  for (const n of ['gueule', 'dard0', 'panache0', 'patte_G', 'tache_T', 'tache_H']) e(n, k); e('queue0', !k); e('griffe_G', !k); e('lame_D', lame); e('avant_D', !lame); const m = o.get('meche_C'); if (m) { m.rotation.z = k ? .36 : 0; m.scale.set(1, k ? .74 : 1, 1); }
  P.anim.apres ||= (A, dt) => {
    F.k += (F.vk - F.k) * Math.min(1, dt * 14); F.b += (F.vb - F.b) * Math.min(1, dt * 14); if (F.k < .004) return; A.racine.updateWorldMatrix(true, false); A.racine.getWorldQuaternion(R).invert();
    if (F.b > .004) for (const [n, q] of POSE) { const b = o.get(n); b.parent.updateWorldMatrix(true, false); b.parent.getWorldQuaternion(a).premultiply(R).invert(); b.quaternion.slerp(t.copy(a).multiply(q), F.b); }
    o.get('tete').quaternion.multiply(t.setFromAxisAngle(new THREE.Vector3(0, 0, 1), .24 * F.k * (1 - F.b)));
  };
};

// Le rétroviseur : on y voit vraiment la route derrière soi. Et ce qui court dessus.
import * as THREE from 'three';
const V3 = THREE.Vector3, a = new V3(), b = new V3(), OU = { van: [.13, 1.80, .98], auto: [.08, 1.33, .52] };
export class Retro {
  constructor(J) {
    this.J = J; this.rt = new THREE.WebGLRenderTarget(420, 120, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); this.cam = new THREE.PerspectiveCamera(17, 3.5, .1, 260); const g = new THREE.PlaneGeometry(.32, .092), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setX(i, 1 - u.getX(i));
    this.m = new THREE.Group(); this.v = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: this.rt.texture, color: new THREE.Color(1.7, 1.8, 2), toneMapped: false })); this.dos = new THREE.Mesh(new THREE.BoxGeometry(.345, .115, .025), new THREE.MeshBasicMaterial({ color: '#050506' })); this.dos.position.z = -.016; const tige = new THREE.Mesh(new THREE.BoxGeometry(.02, .14, .02), this.dos.material); tige.position.set(0, .1, -.03); this.m.add(this.v, this.dos, tige); this.m.visible = false; J.scene3.add(this.m); this.n = 0;
  }
  // appelé juste avant l'image, chez celui qui est dans la cabine
  maj(q) {
    const v = q?.v, o = v && OU[v.type], J = this.J; if (!o || !v.g || J.scene?.enCine) { this.m.visible = false; return; } const m = this.m; m.visible = true; v.g.updateMatrixWorld(true); m.position.set(...o).applyMatrix4(v.g.matrixWorld); m.lookAt(J.cam.position); if (this.n++ % 2) return;
    const c = this.cam, L = v.T.L; c.position.set(0, v.T.H * .74, -L - .15).applyMatrix4(v.g.matrixWorld); c.lookAt(a.set(0, v.T.H * .66, -L - 12).applyMatrix4(v.g.matrixWorld)); c.updateMatrixWorld(); m.visible = false; J.rendu.vue(c, this.rt, J.monde); m.visible = true;
  }
  libere() { this.m.removeFromParent(); this.rt.dispose(); this.v.geometry.dispose(); this.v.material.dispose(); this.dos.geometry.dispose(); this.dos.material.dispose(); }
}

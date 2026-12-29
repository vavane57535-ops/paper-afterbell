import * as THREE from 'three'; // provisoire
export class Local { constructor(j) { this.j = j; this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(); } async charge() {} allume() {} dort() {} maj() {} retour() { this.r = 1; } generique(o) { this.g = o; } }

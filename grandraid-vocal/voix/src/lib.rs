//! Oreille de l'appli : dit si une personne parle, crie, ou si c'est juste du bruit (un souffle dans le micro compte comme du bruit).
//!
//! Entrée : son mono 16 kHz, par paquets de taille quelconque. Une instance par personne. Rien n'est enregistré.
//! Trois avis sont croisés toutes les 16 ms : un petit réseau de neurones « voix / pas voix » (earshot), le volume
//! comparé à la voix habituelle de la personne, et la forme du son (note tenue ou turbulence d'air).

use realfft::{num_complex::Complex, ComplexToReal, RealFftPlanner, RealToComplex};
use std::sync::Arc;

pub const HZ: usize = 16_000;
const PAS: usize = 256; // 16 ms
const FEN: usize = 512; // 32 ms
const FFT: usize = 1024;

#[derive(Clone, Copy, PartialEq, Eq, Debug, Default)]
pub enum Etat {
    #[default]
    Silence,
    Parle,
    Crie,
}

/// Forme de la bouche pendant la parole.
#[derive(Clone, Copy, PartialEq, Eq, Debug, Default)]
pub enum Forme {
    #[default]
    Fermee,
    /// à peine entrouverte
    Entre,
    Petite,
    Grande,
    Ronde,
}

#[derive(Clone, Copy, Debug)]
pub struct Reglages {
    /// 0 = il faut une voix très nette, 1 = réagit au moindre murmure
    pub sensibilite: f32,
    /// dB au-dessus de la voix habituelle pour que ça compte comme un cri
    pub cri_db: f32,
    /// en dessous de ce volume (dBFS), jamais de parole
    pub plancher_db: f32,
    /// gain appliqué avant l'analyse (dB), pour un micro trop faible
    pub gain_db: f32,
}

impl Default for Reglages {
    fn default() -> Self {
        Self { sensibilite: 0.5, cri_db: 9.0, plancher_db: -52.0, gain_db: 0.0 }
    }
}

/// Mesures d'une tranche de 16 ms (affichées dans les réglages et dans l'outil de test).
#[derive(Clone, Copy, Default, Debug)]
pub struct Mesure {
    pub db: f32,      // volume
    pub voix: f32,    // avis du réseau 0..1
    pub note: f32,    // 0 = bruit, 1 = note parfaitement tenue
    pub hauteur: f32, // Hz
    pub graves: f32,  // part d'énergie sous 300 Hz
    pub plat: f32,    // 0 = pics nets, 1 = bruit plat (300-4000 Hz)
    pub effort: f32,  // dB : 1-4 kHz par rapport à 100-1000 Hz
    pub centre: f32,  // Hz : centre de gravité 200-4000 Hz
}

pub struct Analyseur {
    pub reglages: Reglages,
    vad: Box<earshot::Detector>,
    r2c: Arc<dyn RealToComplex<f32>>,
    c2r: Arc<dyn ComplexToReal<f32>>,
    fenetre: [f32; FEN],
    acf_fen: Vec<f32>,
    hist: [f32; FEN],
    att: [f32; PAS],
    n: usize,
    buf: Vec<f32>,
    spec: Vec<Complex<f32>>,
    acf: Vec<f32>,
    pub m: Mesure,
    /// volume habituel de la voix de la personne (dBFS), appris tout seul
    pub habitude: f32,
    hauteur_hab: f32,
    fond: f32,
    fond_min: f32,
    fond_t: u32,
    voix_liss: f32,
    db_liss: f32,
    /// part de tranches récentes (~0,25 s) qui portent une vraie note : la signature d'une voix, jamais d'un souffle
    timbre: f32,
    appris: u32,
    part_cri: f32,
    compte_voix: f32,
    reste_voix: u32,
    compte_cri: f32,
    reste_cri: u32,
    /// premier son qui ressemble à une voix : la bouche s'entrouvre tout de suite, et se referme si ça ne se confirme pas
    soupcon: u32,
    attente: u32,
    faux: u32,
    ouverture: f32,
    forme: Forme,
    forme_t: u32,
    etat: Etat,
}

const TR: f32 = PAS as f32 / HZ as f32;
fn tranches(s: f32) -> u32 {
    (s / TR).round() as u32
}
fn db(x: f32) -> f32 {
    10.0 * x.max(1e-12).log10()
}

impl Default for Analyseur {
    fn default() -> Self {
        Self::new(Reglages::default())
    }
}

impl Analyseur {
    pub fn new(reglages: Reglages) -> Self {
        let mut p = RealFftPlanner::<f32>::new();
        let (r2c, c2r) = (p.plan_fft_forward(FFT), p.plan_fft_inverse(FFT));
        let mut fenetre = [0.0; FEN];
        for (i, f) in fenetre.iter_mut().enumerate() {
            *f = 0.5 - 0.5 * (2.0 * std::f32::consts::PI * i as f32 / FEN as f32).cos();
        }
        let mut s = Self {
            reglages, vad: earshot::Detector::default_boxed(),
            buf: r2c.make_input_vec(), spec: r2c.make_output_vec(), acf: c2r.make_output_vec(), r2c, c2r, fenetre, acf_fen: vec![],
            hist: [0.0; FEN], att: [0.0; PAS], n: 0, m: Mesure::default(), habitude: -27.0, hauteur_hab: 150.0, fond: -60.0, fond_min: 0.0, fond_t: 0,
            voix_liss: 0.0, db_liss: -90.0, timbre: 0.0, appris: 0, part_cri: 0.0, compte_voix: 0.0, reste_voix: 0, compte_cri: 0.0, reste_cri: 0, soupcon: 0, attente: 0, faux: 0,
            ouverture: 0.0, forme: Forme::Fermee, forme_t: 0, etat: Etat::Silence,
        };
        // autocorrélation de la fenêtre seule : sert à corriger le biais aux grands décalages
        s.buf[..FEN].copy_from_slice(&fenetre);
        s.buf[FEN..].fill(0.0);
        s.autocorrelation();
        s.acf_fen = s.acf.iter().map(|v| v / s.acf[0]).collect();
        s
    }

    fn autocorrelation(&mut self) {
        self.r2c.process(&mut self.buf, &mut self.spec).unwrap();
        for c in self.spec.iter_mut() {
            *c = Complex::new(c.norm_sqr(), 0.0);
        }
        self.c2r.process(&mut self.spec, &mut self.acf).unwrap();
    }

    /// Son reçu (mono 16 kHz).
    pub fn pousse(&mut self, pcm: &[i16]) {
        let g = 10f32.powf(self.reglages.gain_db / 20.0) / 32768.0;
        for &e in pcm {
            self.att[self.n] = (e as f32 * g).clamp(-1.0, 1.0);
            self.n += 1;
            if self.n == PAS {
                self.n = 0;
                self.tranche();
            }
        }
    }

    /// Discord n'envoie plus rien pour cette personne (micro fermé) : on avance de `ms` de silence.
    pub fn silence(&mut self, ms: u32) {
        let z = [0i16; 160];
        for _ in 0..ms / 10 {
            self.pousse(&z);
        }
    }

    fn mesure(&mut self) {
        self.hist.copy_within(PAS.., 0);
        self.hist[PAS..].copy_from_slice(&self.att);
        let moy = self.att.iter().sum::<f32>() / PAS as f32;
        let p = self.att.iter().map(|v| (v - moy) * (v - moy)).sum::<f32>() / PAS as f32;
        self.m.db = db(p);
        let mut i16s = [0i16; PAS];
        for (d, s) in i16s.iter_mut().zip(&self.att) {
            *d = (s * 32767.0) as i16;
        }
        self.m.voix = self.vad.predict(&i16s[..]).as_f32();
        if self.m.db < -70.0 {
            self.m = Mesure { db: self.m.db, voix: 0.0, ..Default::default() };
            return;
        }
        let moy = self.hist.iter().sum::<f32>() / FEN as f32;
        for i in 0..FEN {
            self.buf[i] = (self.hist[i] - moy) * self.fenetre[i];
        }
        self.buf[FEN..].fill(0.0);
        self.r2c.process(&mut self.buf, &mut self.spec).unwrap();
        // bandes
        let hz = HZ as f32 / FFT as f32;
        let (mut tot, mut bas, mut corps, mut haut, mut lg, mut ar, mut n, mut c0, mut c1) = (1e-12f32, 0.0f32, 1e-12f32, 1e-12f32, 0.0f32, 1e-12f32, 0.0f32, 1e-12f32, 0.0f32);
        for (i, c) in self.spec.iter_mut().enumerate() {
            let (f, e) = (i as f32 * hz, c.norm_sqr());
            tot += e;
            if f < 300.0 { bas += e }
            if (100.0..1000.0).contains(&f) { corps += e }
            if (1000.0..4000.0).contains(&f) { haut += e }
            if (300.0..4000.0).contains(&f) { lg += (e + 1e-10).ln(); ar += e; n += 1.0 }
            if (200.0..4000.0).contains(&f) { c0 += e; c1 += e * f }
            // les graves sont coupés : un souffle y fait des vagues qui ressemblent à une note, une voix garde ses harmoniques plus haut
            *c = Complex::new(if !(150.0..3800.0).contains(&f) { 0.0 } else { e.powf(0.8) }, 0.0);
        }
        self.m.graves = bas / tot;
        self.m.effort = db(haut / corps);
        self.m.plat = ((lg / n).exp() / (ar / n)).min(1.0);
        self.m.centre = c1 / c0;
        // hauteur : plus haut pic de l'autocorrélation entre 75 et 800 Hz
        self.c2r.process(&mut self.spec, &mut self.acf).unwrap();
        let a0 = self.acf[0].max(1e-12);
        let (mut mieux, mut ou) = (0.0f32, 0usize);
        for l in HZ / 800..=HZ / 75 {
            let v = self.acf[l] / a0 / self.acf_fen[l].max(0.15);
            if v > mieux * 1.04 && self.acf[l] >= self.acf[l - 1] && self.acf[l] >= self.acf[l + 1] { mieux = v; ou = l }
        }
        self.m.note = mieux.min(1.0);
        self.m.hauteur = if ou > 0 { HZ as f32 / ou as f32 } else { 0.0 };
    }

    fn tranche(&mut self) {
        self.mesure();
        let m = self.m;
        let r = self.reglages;
        self.db_liss += (m.db - self.db_liss) * if m.db > self.db_liss { 0.45 } else { 0.18 };
        self.voix_liss += (m.voix - self.voix_liss) * 0.4;

        // bruit de fond : le plus bas volume des dernières secondes (ventilo, aspirateur, bruit continu)
        self.fond_min = self.fond_min.min(self.db_liss);
        self.fond_t += 1;
        if self.fond_t >= tranches(1.6) {
            let c = self.fond_min.max(-75.0);
            self.fond += (c - self.fond) * if c < self.fond { 0.8 } else { 0.6 };
            self.fond_min = 0.0;
            self.fond_t = 0;
        }

        let note = m.note > 0.55 + 0.35 * ((m.graves - 0.45) / 0.4).clamp(0.0, 1.0) && m.db > r.plancher_db && m.graves < 0.9;
        self.timbre += (if note { 1.0 } else { 0.0 } - self.timbre) * if note { 0.16 } else { 0.07 };

        // ---- parole : le réseau doit être d'accord plusieurs tranches de suite, et il faut avoir entendu une vraie note
        let bruyant = ((self.fond + 50.0) / 15.0).clamp(0.0, 1.0); // pièce bruyante : on est plus exigeant
        let seuil = 0.80 - 0.5 * r.sensibilite.clamp(0.0, 1.0) + 0.18 * bruyant;
        let timbre_min = 0.34 - 0.22 * r.sensibilite.clamp(0.0, 1.0);
        let fort = m.db > r.plancher_db && self.db_liss > self.fond + 5.0;
        let oui = fort && m.voix > seuil && self.voix_liss > seuil * 0.75 && self.timbre > timbre_min;
        self.compte_voix = (self.compte_voix + if oui { 1.0 } else if fort && m.voix > seuil * 0.6 && self.timbre > timbre_min { 0.0 } else { -0.7 }).clamp(0.0, 8.0);
        if self.compte_voix >= 3.0 { self.reste_voix = tranches(0.20) }
        self.reste_voix = self.reste_voix.saturating_sub(1);

        // ---- cri : bien plus fort que d'habitude, avec une vraie note (pas un choc sur le micro, pas un souffle)
        let mut dessus = self.db_liss - self.habitude;
        dessus += (m.effort + 4.0).clamp(0.0, 4.0) * 0.6; // voix forcée : plus d'aigus
        if m.hauteur > self.hauteur_hab * 1.45 && m.note > 0.6 { dessus += 2.0 }
        let vraie = self.timbre > 0.36 && m.graves < 0.9 && (m.note > 0.5 || m.voix > seuil);
        let prudence = if self.appris < 250 { 4.0 } else { 0.0 }; // tant qu'on ne connaît pas sa voix normale
        let crie = vraie && self.db_liss > -24.0 && dessus > r.cri_db + prudence;
        self.compte_cri = (self.compte_cri + if crie { 1.0 } else { -0.8 }).clamp(0.0, 10.0);
        if self.compte_cri >= 7.0 { self.reste_cri = tranches(0.26) }
        self.reste_cri = self.reste_cri.saturating_sub(1);

        // ---- habitude : apprise pendant la parole, vite au début puis lentement
        if oui && m.note > 0.5 && m.db > self.habitude - 14.0 {
            self.appris = self.appris.saturating_add(1);
            // un cri n'est pas la voix normale… sauf si la personne « crie » tout le temps : c'est juste qu'elle parle fort
            let haut = self.reste_cri > 0 || dessus > r.cri_db * 0.7;
            self.part_cri += (if haut { 1.0 } else { 0.0 } - self.part_cri) * 0.003;
            let v = (1.0 / (self.appris as f32 + 150.0)).max(0.004) * if haut { 0.25 + 2.5 * (self.part_cri - 0.35).max(0.0) } else { 1.0 };
            self.habitude += (self.db_liss.clamp(-45.0, -13.0) - self.habitude) * v;
            self.hauteur_hab += (m.hauteur.clamp(80.0, 320.0) - self.hauteur_hab) * v;
        }

        // ---- tout début d'un mot : on n'attend pas d'être sûr pour entrouvrir la bouche. Si ce n'était pas une voix, on se méfie de plus en plus.
        let sur = self.reste_cri > 0 || self.reste_voix > 0;
        self.attente = self.attente.saturating_sub(1);
        if sur { if self.soupcon > 0 || self.compte_voix >= 6.0 { self.faux = self.faux.saturating_sub(1) } self.soupcon = 0; self.attente = self.attente.min(2) }
        else if self.soupcon > 0 { self.soupcon -= 1; if self.soupcon == 0 { self.faux = (self.faux + 1).min(6); self.attente = tranches(0.25 * (1 << self.faux) as f32) } }
        else if self.attente == 0 && m.db > r.plancher_db + 4.0 && m.db > self.fond + 9.0 && m.db > self.habitude - 20.0
            && note && m.plat < 0.18 && m.graves < 0.8 && m.voix > seuil * 0.8 { self.soupcon = tranches(0.11) }

        self.etat = if self.reste_cri > 0 { Etat::Crie } else if self.reste_voix > 0 || self.soupcon > 0 { Etat::Parle } else { Etat::Silence };

        // ---- bouche
        let cible = match self.etat {
            Etat::Silence => 0.0,
            _ => ((m.db - (self.habitude - 16.0)) / 20.0).clamp(0.0, 1.0),
        };
        self.ouverture += (cible - self.ouverture) * if cible > self.ouverture { 0.6 } else { 0.35 };
        self.forme_t += 1;
        let o = self.ouverture;
        let f = if self.etat == Etat::Silence { Forme::Fermee }
            else if !sur { Forme::Entre }
            else if o < 0.13 { Forme::Fermee }
            else if o < 0.34 { Forme::Entre }
            else if m.note > 0.55 && m.centre < 620.0 { Forme::Ronde }
            else if o > 0.66 { Forme::Grande }
            else { Forme::Petite };
        if f != self.forme && (self.forme == Forme::Fermee || self.forme_t >= tranches(0.065)) { self.forme = f; self.forme_t = 0 }
    }

    pub fn etat(&self) -> Etat { self.etat }
    pub fn forme(&self) -> Forme { self.forme }
    /// 0 = bouche fermée, 1 = grande ouverte
    pub fn ouverture(&self) -> f32 { self.ouverture }
    /// volume lissé (dBFS)
    pub fn niveau(&self) -> f32 { self.db_liss }
    pub fn fond(&self) -> f32 { self.fond }
    /// reprend le volume habituel appris lors d'une session précédente
    pub fn reprend_habitude(&mut self, db: f32) { self.habitude = db.clamp(-45.0, -13.0); self.appris = 400 }
    pub fn a_appris(&self) -> bool { self.appris > 400 }
}

#[cfg(test)]
mod essais {
    use super::*;
    struct Alea(u32);
    impl Alea { fn n(&mut self) -> f32 { self.0 = self.0.wrapping_mul(1664525).wrapping_add(1013904223); (self.0 >> 8) as f32 / 8388608.0 - 1.0 } }
    fn passe(a: &mut Analyseur, s: &[f32]) -> [usize; 3] { let mut n = [0; 3]; for c in s.chunks(320) { let v: Vec<i16> = c.iter().map(|x| (x.clamp(-1.0, 1.0) * 32767.0) as i16).collect(); a.pousse(&v); n[a.etat() as usize] += 1 } n }
    #[test]
    fn silence_et_bruit_blanc_ne_parlent_pas() {
        let mut r = Alea(1); let mut a = Analyseur::default();
        assert_eq!(passe(&mut a, &vec![0.0; 16000])[1..], [0, 0]);
        let b: Vec<f32> = (0..16000 * 5).map(|_| r.n() * 0.3).collect(); let n = passe(&mut a, &b);
        assert_eq!((n[1], n[2]), (0, 0), "le bruit ne doit jamais faire parler ni crier");
    }
    #[test]
    fn souffler_ne_fait_rien() {
        let mut r = Alea(7); let mut a = Analyseur::default(); passe(&mut a, &vec![0.0; 16000]);
        let (mut y, mut z) = (0.0, 0.0); let s: Vec<f32> = (0..16000).map(|_| { let x = r.n(); y += (x - y) * 0.06; z += (y - z) * 0.3; (z * 2.2 + x * 0.02).clamp(-0.9, 0.9) }).collect();
        let n = passe(&mut a, &s); assert_eq!((n[1], n[2]), (0, 0), "{n:?}");
    }
    #[test]
    fn claquement_ignore() {
        let mut r = Alea(3); let mut a = Analyseur::default(); passe(&mut a, &vec![0.0; 16000]);
        let s: Vec<f32> = (0..16000 * 2).map(|i| { let t = (i % 3200) as f32 / 16000.0; r.n() * 0.8 * (-t * 180.0).exp() }).collect();
        assert_eq!(passe(&mut a, &s)[1..], [0, 0]);
    }
}

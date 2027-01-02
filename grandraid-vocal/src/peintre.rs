//! Un perso tout habillé (images, skin, cadre, flammes…) : la même recette sert à l'écran et dans les clips.
use crate::{film::{Film, Tampon}, habit::{Gabarit, Habit, Tenue}, perso::{Cle, Jeu}};
use marionnette::joue::Image;
use std::sync::Arc;
use voix::Etat;

#[derive(Clone)]
pub enum Corps { Film(Arc<Film>), Png(Arc<Jeu>, Cle) }
impl Corps {
    pub fn cle(&self) -> &Cle { match self { Corps::Film(f) => &f.cle, Corps::Png(_, c) => c } }
    pub fn taille(&self) -> (usize, usize) { match self { Corps::Film(f) => (f.l, f.h), Corps::Png(j, _) => (j.l, j.h) } }
    pub fn gabarit(&self) -> Gabarit { match self { Corps::Film(f) => f.gabarit(), Corps::Png(j, c) => j.gabarit(c.hauteur) } }
}
/// Un texte déjà dessiné
pub struct Texte { pub l: usize, pub h: usize, pub px: Vec<u32> }

/// Tout ce qui ne change pas d'une image à l'autre.
#[derive(Clone)]
pub struct Allure { pub id: u64, pub corps: Corps, pub miroir: bool, pub tenue: Tenue, pub gris: bool, pub grave: Option<Arc<Texte>> }
/// Ce qui change à chaque image. `dec` : bond du perso dans son cadre, en part de sa hauteur.
#[derive(Clone, Copy, PartialEq)]
pub struct Pas { pub im: Image, pub tic: u64, pub voix: (Etat, f32), pub dec: (f32, f32) }

#[derive(Default)]
pub struct Peintre { pub habit: Option<Habit>, pub tic: u64, feuille: Vec<u32>, habille: Vec<u32> }
impl Peintre {
    /// Prépare l'habit ; `grave` peut être posé après, quand on connaît la place de la plaque.
    pub fn new(a: &Allure) -> Self {
        let mut g = a.corps.gabarit();
        if a.miroir { g.ancre[0] = g.l as i32 - g.ancre[0] }
        // un cadre attend des images de perso faites pour lui
        let va = a.tenue.cadre().is_none() || a.corps.cle().cadre || matches!(a.corps, Corps::Png(..));
        let mut p = Self { habit: if va { Habit::new(&a.tenue, g, a.id as u32) } else { None }, ..Default::default() };
        p.grave(a);
        p
    }
    pub fn grave(&mut self, a: &Allure) { if let (Some(h), Some(t)) = (&mut self.habit, &a.grave) { h.nom = Some((t.l, t.h, t.px.clone())) } }
    pub fn taille(&self, a: &Allure) -> (usize, usize) { self.habit.as_ref().map_or_else(|| a.corps.taille(), |h| (h.l, h.h)) }
    /// Point posé sur l'écran (milieu des pieds, ou du bas du cadre), largeur et hauteur de ce qu'on attrape.
    pub fn repere(&self, a: &Allure) -> ([i32; 2], [i32; 2]) {
        if let Some(h) = &self.habit { return (h.ancre, h.corps) }
        let g = a.corps.gabarit();
        ([if a.miroir { g.l as i32 - g.ancre[0] } else { g.ancre[0] }, g.ancre[1]], g.corps)
    }
    pub fn image(&mut self, a: &Allure, p: &Pas, tampon: &mut Tampon) -> Option<&[u32]> {
        let (l, h) = a.corps.taille();
        self.feuille.resize(l * h, 0);
        let src = &mut self.feuille[..];
        match &a.corps {
            Corps::Film(f) => if !f.compose(&p.im, a.miroir, src, tampon) { return None },
            Corps::Png(j, _) => { src.copy_from_slice(&j.vues[p.im.scene as usize]); if a.miroir { for l in src.chunks_exact_mut(l) { l.reverse() } } }
        }
        if a.gris { for p in src.iter_mut() { if *p != 0 { let a = *p >> 24; let g = (((*p >> 16 & 255) * 77 + (*p >> 8 & 255) * 150 + (*p & 255) * 29) >> 8) * 3 / 4; *p = a << 24 | g << 16 | g << 8 | g } } }
        let n = if self.tic == 0 { 1 } else { p.tic.saturating_sub(self.tic).min(4) as u32 };
        self.tic = p.tic;
        let Some(h) = &mut self.habit else { return Some(&self.feuille) };
        self.habille.resize(h.l * h.h, 0);
        let tete = match &a.corps { Corps::Film(f) => f.tete(&p.im, a.miroir), _ => None };
        h.compose(&self.feuille, n, p.voix.0, p.voix.1, [p.dec.0, p.dec.1].map(|v| v * a.corps.cle().hauteur as f32), tete, &mut self.habille);
        Some(&self.habille)
    }
}

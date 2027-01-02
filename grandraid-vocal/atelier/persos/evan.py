from decoupe import *
def decoupe(B):
    d = Decoupe(B); M = d.mor
    d.morceau('tete', [(180, 345), (300, 575), (425, 502), (480, 482), (562, 472), (592, 466), (606, 472), (640, 480), (672, 479), (712, 468), (752, 446), (775, 420), (860, 190), (600, 60), (360, 60)], jeu=6)
    Dt = d.enleve(d.trou)
    d.morceau('brasG', [(625, 476), (600, 462), (520, 470), (430, 540), (425, 575), (370, 590), (345, 640), (345, 760), (440, 805), (497, 805), (497, 755), (517, 735), (516, 700), (502, 680), (513, 662), (507, 642), (515, 618), (502, 594), (488, 582), (505, 545), (535, 520), (600, 498)], jeu=5, trait=3, noir=30)
    F1 = d.trou; D1 = d.enleve(F1)
    d.morceau('brasD', [(662, 505), (670, 482), (685, 474), (712, 500), (712, 560), (740, 600), (790, 555), (830, 590), (1000, 640), (1000, 780), (790, 780), (776, 712), (752, 709), (743, 690), (716, 668), (716, 645), (690, 615), (680, 580), (670, 540)], jeu=5, trait=3, noir=30)
    F2 = d.trou; D2 = d.enleve(F2); R = d.reste; X = D1 | D2 | Dt
    # épaules et cou, sous la tête
    M['brasG'] = d.comble(M['brasG'], Dt & ~F1, [(618, 466), (596, 463), (572, 466), (548, 476), (560, 488), (606, 496), (624, 482)] , source=[(530, 478), (604, 478), (604, 492), (540, 492)], seul=True)
    M['brasD'] = d.comble(M['brasD'], Dt & ~F2, [(668, 490), (672, 470), (690, 466), (700, 486)], seul=True)
    # corps : flanc caché par le bras de droite, dos caché par le bras de gauche, cou
    R = d.comble(R, X, [(590, 425), (684, 425), (684, 500), (640, 540), (560, 560), (512, 596), (484, 590), (498, 548), (530, 512), (575, 488), (590, 470)], source=[(500, 500), (660, 480), (660, 508), (560, 515), (520, 590), (500, 585)], noir=18)
    R = d.comble(R, X, [(640, 480), (684, 480), (693, 520), (695, 570), (690, 618), (660, 620), (640, 540)], source=[(620, 520), (668, 520), (684, 605), (670, 620), (630, 560)])
    M['corps'] = R
    return {n: M[n] for n in ('corps', 'brasG', 'brasD', 'tete')}
D = dict(sens=1, hanche=(650, 640), pieds=835, epaules=(630, 500), cou=(638, 476), crane=(655, 325, 178, 190, 120), bosses=[(728, 430, 55, 40), (670, 440, 90, 14), (600, 190, 60, -25), (820, 240, 60, -40)],
    piques=[((560, 150), (378, 83), 70), ((470, 260), (188, 343), 85), ((500, 400), (303, 565), 85)], oreilles=[((604, 240), (596, 135), 48), ((788, 285), (845, 203), 48)],
    sourcils=[(630, 290, 120, 80, 4, -20), (780, 325, 60, 60, 0, -14), (706, 365, 75, 60, 0, -14)], pupilles=[(619, 378, 44, 62), (724, 397, 34, 50)],
    membres=dict(brasG=dict(os=[(600, 486), (478, 520), (450, 590), (430, 780)], souple=30), brasD=dict(os=[(682, 488), (692, 595), (790, 645), (960, 690)], souple=26)),
    buste=(140, 40, 1000, 720), portrait=(150, 40, 900, 560), taille_effets=130, air=(758, 466), cri_air=(806, 448), pente_cri=-8,
    calme=dict(brasG0=1.5, brasG2=3, brasD0=-1.5, brasD1=-2, brasD2=-4),
    gestes=dict(
        explique=(1.7, [(0, dict(brasD0=-16, brasD1=-26, brasD2=-22, lacet=8, roul=3, tang=-3, penche=2, sourcil=.5, regx=3)), (.38, dict(brasD0=-8, brasD1=-6, brasD2=16, lacet=5, roul=-1, tang=4, ty=5)), (.68, dict(brasD0=-18, brasD1=-30, brasD2=-30, lacet=10, roul=4, tang=-2, sourcil=.6, ty=-4)), (1.0, dict(brasD0=-8, brasD1=-12, brasD2=8, lacet=4, roul=0, tang=3))]),
        poing=(1.6, [(0, dict(brasG0=24, brasG1=16, brasG2=22, lacet=-9, roul=-5, tang=2, penche=-3, bx=-6, sourcil=-.5, regx=-3)), (.3, dict(brasG0=14, brasG1=2, brasG2=-6, lacet=-6, roul=-2, tang=6, ty=6, penche=-1, sourcil=-.6)), (.55, dict(brasG0=26, brasG1=18, brasG2=26, lacet=-10, roul=-6, tang=0, sourcil=-.4)), (.8, dict(brasG0=15, brasG1=4, brasG2=-4, lacet=-5, tang=6, ty=5, sourcil=-.6))]),
        hausse=(1.5, [(0, dict(brasG0=22, brasG1=24, brasG2=16, brasD0=-20, brasD1=-22, brasD2=-26, roul=8, tang=-4, ty=-8, resp=1.5, sourcil=1, lacet=2, ecrase=.02)), (.55, dict(brasG0=12, brasG1=12, brasG2=8, brasD0=-10, brasD1=-12, brasD2=-10, roul=-6, tang=2, sourcil=.6, lacet=-4))]),
        hoche=(1.4, [(0, dict(tang=7, ty=7, lacet=6, penche=2, brasD2=12, sourcil=-.2)), (.2, dict(tang=-5, ty=-5, lacet=7, sourcil=.4, brasD1=-8)), (.42, dict(tang=7, ty=6, lacet=4, penche=2, brasD2=10)), (.64, dict(tang=-3, ty=-2, lacet=2, sourcil=.3))]),
        tourne=(1.6, [(0, dict(lacet=-14, roul=-5, tx=-8, bx=-7, penche=-2, regx=-5, brasG0=8, brasD1=-6)), (.6, dict(lacet=12, roul=5, tx=8, bx=7, penche=2, regx=5, brasD1=-16, brasD2=-10, tang=-2)), (.95, dict(lacet=6, roul=2, tang=4, regx=2))])),
    cri=dict(tang=-9, roul=-7, lacet=-2, zoom=.07, ecrase=.035, penche=-5, ty=-6, sourcil=-.8, brasG0=30, brasG1=16, brasG2=18, brasD0=-16, brasD1=2, brasD2=-24, bx=-4),
    souffler=dict(tang=3, roul=5, lacet=9, tx=12, penche=6, bx=6, brasG0=-6, brasG1=-10, brasD0=10, brasD1=12, brasD2=14))

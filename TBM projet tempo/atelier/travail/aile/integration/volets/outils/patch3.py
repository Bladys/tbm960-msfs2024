# -*- coding: utf-8 -*-
"""volet : bout interieur contre le karman, trait noir a 15 mm sous le joint"""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_volet.py", [
    ('VI, NI, NE, VE = plan("volet_i"), plan("echancrure_i"), plan("echancrure_e"), plan("volet_e")      # bouts du volet et bords des echancrures',
     '_TV = -67.1                                                                          # bout interieur : 5 mm au-dela du plan commun volet_i (-62), pour suivre le karman du fuselage a 4 mm (il est a t = -70,6 de s = 210 a 375)\nVI, NI, NE, VE = T0["I"] + _TV, plan("echancrure_i"), plan("echancrure_e"), plan("volet_e")      # bouts du volet et bords des echancrures'),
    ('# coin avant de la langue interieure : suit le plan commun volet_i. Jusqu\'a t = -40, quart d\'ellipse ; au-dela, courbe relevee sur la photo DGA (volet reel : bout a t = -62, contre le karman), mise a l\'echelle du plan\n_TV = G.PLANS["volet_i"][1]; EB = -10.0 - _TV\n_COIN = [(76, -8), (78, -16), (83.5, -24), (91, -32), (103, -39.5), (120, -44.5), (142, -47), (170, -49), (205, -52), (240, -55), (270, -58), (300, -60.5), (330, -62)]',
     '# coin avant de la langue interieure, (s, t) : forme relevee sur la photo DGA (76, -8) (83,5, -24) (103, -39,5) (142, -47) (205, -52) (330, -62), poussee vers le fuselage de 0 mm au rail a 12 mm a la levre [E] : le bord du karman du modele y est plus rentre que sur la photo,\n# et volet rentre une fente noire de 18 mm s\'ouvrait ; elle fait maintenant 4 a 6 mm partout (mesure sur references/avion.blend : karman a t = -62,1 en s = 120, -65,4 en 150, -68,8 en 180, -71,2 en 225, -70,6 de 255 a 375)\nEB = -10.0 - _TV\n_COIN = [(76, -8), (78, -16), (83.5, -26), (91, -36.5), (103, -48.5), (120, -56.8), (142, -60.4), (170, -63.8), (205, -66.6), (240, -67.1)]'),
    ('C[:, 1] = VI + EB + (C[:, 1] + 10) * EB / 52.0;', 'C[:, 1] = T0["I"] + C[:, 1];'),
    ('def _lame(s): return 16.5 - 1.1 * min(s, 200.0) / 200.0 - 5.0 * max(0.0, (s - 200.0) / (SU.s_bf(VE) - 200.0)) ** 2      # [M] de combien elle descend sous l\'intrados, par-dessus le flanc du carenage mobile : 17 a 14 mm de s = 26 a 190, 12 vers 230, 9,5 au bord de fuite (N755JG) ; 8 a 12 d\'apres la hauteur de la plaque sur T7-LCNH, 2 a 5 sur F-WWRR',
     'def _lame(s): return 10.0 + 2.0 * min(1.0, max(0.0, s / 100.0)) - 2.0 * max(0.0, (s - 250.0) / (SU.s_bf(VE) - 250.0))      # [M] F-HAHF (vrai TBM 960, camera calee) : le trait noir du bas court a 13,5 mm sous le joint devant, 15 au milieu, 17 au bout, vu de cote ; elle descend donc de 10 a 12 mm sous l\'intrados, par-dessus le flanc du carenage mobile (N755JG, TBM plus ancien : 17 a 14 ; T7-LCNH 8 a 12)'),
    ('f = lambda s, t: SU.bas(s, VE) - _lame(s) - 2.5 - 3.0 * float(np.clip((s - 30) / 200, 0, 1));', 'f = lambda s, t: SU.bas(s, VE) - _lame(s) - 2.9;'),
    ('LIGNES = [dict(genre="joint", largeur=.028, P=_trait_bout())]', '''def _trait_bout_i():
    """[M] +-10 mm, F-WWRR et N2PD vus de dessus : trait fin de l'extrados pres du karman, a 32 mm de lui a la levre et 59 mm au bord de fuite"""
    s1 = SU.s_bf(T0["I"] - 12.0) - 1.0; return vers_h(np.array([SU.pt(SU.w_s(s, t), t) for s, t in zip(np.linspace(118.0, s1, 11), np.linspace(T0["I"] - 30.0, T0["I"] - 12.0, 11))])).tolist()


LIGNES = [dict(genre="joint", largeur=.028, P=_trait_bout()), dict(genre="joint", largeur=.028, P=_trait_bout_i())]'''),
])

# -*- coding: utf-8 -*-
"""Tour 1, reglages d'une ligne : boudins noirs unis et brillants, saletes trois a quatre fois plus faibles et seulement pres d'une source, glace des feux sombre, bout interieur du boudin a 29,7 pouces."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from remplace import remplace
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "aile"); essai = "essai" in sys.argv
remplace(A + "/patine_aile.py", [
('''    p = F.est("fuselage_ext", "vis_peinte"); voile(F, p, .012, 9.0, g); poussiere(F, p, .030, POUSSIERE, g + 1, 7.0); creux(F, p, .20, (.060, .052, .042), .55, g + 2, .8)
    b = p & (F.N[..., 1] < -.3); k = b * np.clip(-.10 + .45 * br(F, b, (2.6, 2.6, 18.0), 4, g + 3), 0, 1); F.teinte(k * .075, (.190, .180, .160), .30)
    x, a = F.P[..., 0], F.P[..., 2]; r = b & (np.abs(x - G.X_JAMBE) < 22) & (a < -166); eclats(F, r, .030,''',
'''    p = F.est("fuselage_ext", "vis_peinte"); creux(F, p, .06, (.060, .052, .042), .55, g + 2, .8)      # peau brillante et unie : ni voile, ni poussiere, ni film gris ; il ne reste que l'ombre des creux
    b = p & (F.N[..., 1] < -.3)
    x, a = F.P[..., 0], F.P[..., 2]; r = b & (np.abs(x - G.X_JAMBE) < 22) & (a < -166); eclats(F, r, .008,'''),
('F.teinte(k * .14, (.300, .240, .130), .24)', 'F.teinte(k * .04, (.300, .240, .130), .24)'),
('''    v = F.est("degivreur"); voile(F, v, .040, 3.0, 412); nez = v * np.exp(-((a_ba(x) - a) / 1.1) ** 2); F.teinte(nez * np.clip(.30 + .20 * br(F, v, (2.0, .8, .8), 4, 413), 0, .8), (.052, .051, .049), .60)
    F.teinte(v * np.clip(-.05 + .30 * br(F, v, (5.0, 1.2, 1.2), 4, 414), 0, .6) * .35, (.045, .044, .042), .58); eclats(F, v & (np.abs(a_ba(x) - a) < 1.4), .010, (.020, .055), None, 415, (((.260, .235, .150), .5), ((.160, .150, .120), .5)))      # insectes
''', '''    # boudins de degivrage : noir uni et lustre, sans nuage ni insecte [M] N961PG, N4MD, F-HAHF ; couleur et rugosite dans famille.py (FINITIONS, "degivreur")
'''),
('F.teinte(k * .26, (.130, .100, .066), .34)', 'F.teinte(k * .07, (.130, .100, .066), .34)'),
], essai)
remplace(A + "/famille.py", [
('GLACES = {"verre_feu": ("TBM960_GLACE_FEUX", (.90, .92, .94), .14)}               # glace du bout d\'aile : meme matiere que les glaces du fuselage',
 'GLACES = {"verre_feu": ("TBM960_GLACE_FEUX", (.010, .011, .013), .05)}           # glace du bout d\'aile : sombre et neutre comme le verre du poste ; claire a .14, elle blanchissait toute la baie'),
('''    "meche_noire": ((.0140, .0140, .0145), .60,''', '''    "degivreur": ((.0100, .0100, .0104), .20, 0, 0, 0, ((.03, .03, .03), 0), 0, "boudin de dégivrage en caoutchouc noir, uni et lustré"),      # remplace la finition commune (.42, avec nuages) pour l'aile [M] N961PG, N4MD, F-HAHF : noir uni, brillant comme un miroir ; rugosite [E] .15 a .25
    "meche_noire": ((.0140, .0140, .0145), .60,'''),
('GRAIN = {"nid_blanc": ("maille", .17, .0040),', 'GRAIN = {"degivreur": ("grain", 1.2, .0006), "nid_blanc": ("maille", .17, .0040),'),
], essai)
remplace(A + "/cotes_aile.py", [
('BOUDINS = [(30.7, 110.2), (110.2, 171.3), (171.3, 230.65)]                           # troncons du boudin ;',
 'BOUDINS = [(29.7, 110.2), (110.2, 171.3), (171.3, 230.65)]                           # troncons du boudin ; le bout interieur touche le joint du karman [M] N961PG ;'),
], essai)

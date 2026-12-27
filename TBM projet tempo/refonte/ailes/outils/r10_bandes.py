# -*- coding: utf-8 -*-
"""winglet et volet : les traits peints (LIGNES) deviennent des bandes H posees sur la maille."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/pieces_aile_saumon.py", neufs={"LIGNES": '''def tole_winglet(w):
    """bande rapportee du bord d'attaque du winglet : son joint, 20 mm derriere le nez, sur les deux faces ; pose sur la maille de la peau w"""
    q = lin(246.5, 264.6, 9); return RB.pose("TOLE_WINGLET", RB.faces_carte(w), Carte(True), [(uvq(np.stack([q, np.full(len(q), s * .79)], 1)), "joint_tole", False) for s in (-1, 1)])
'''}, textes=[("import tolerie as T\n", "import rubans as RB\nimport tolerie as T\n"),
  ("    R = []; a = lambda **k: R.append(k); pl, jo, tr = cloison()\n    a(p=winglet(), nom=\"SAUMON_WINGLET\"", "    R = []; a = lambda **k: R.append(k); pl, jo, tr = cloison(); wi = winglet()\n    a(p=tole_winglet(wi), nom=\"TOLE_WINGLET\", os_=\"AILE\", libelle=\"Joint de la bande rapportée du bord d'attaque du winglet\", ref=\"[M] photos de N961PG et N960AH\", eclate=(14, 4, 0), atlas=\"H\", ouvert=1, niv=2)\n    a(p=wi, nom=\"SAUMON_WINGLET\"")], essai=essai)
change(R + "/aile/pieces_aile_volet.py", neufs={"LIGNES": "", "_trait_bout": '''def tole_volet(o):
    """[M] deux joints fins de l'extrados, plaques sur la maille du corps o : pres du bout exterieur, a l'aplomb de la nervure (photo DGA) ; pres du karman, a 54 mm de lui a la levre et 72 mm au bord de fuite (N2PD vu de l'arriere, +-5 mm)"""
    t = T0["E"] - 40.5; L = [[SU.pt(SU.w_s(s, t), t) for s in np.linspace(SE + 6, SU.s_bf(t) - 1.0, 9)], [SU.pt(SU.w_s(s, t), t) for s, t in zip(np.linspace(118.0, SU.s_bf(T0["I"] + 5.0) - 1.0, 11), np.linspace(T0["I"] - 8.0, T0["I"] + 5.0, 11))]]
    return somme([RB.ruban(*RB.sur_maillage(o, vers_h(np.array(P)), dehors=(0, 1, 0)), "joint_tole", leve=.006) for P in L])
''', "_trait_bout_i": ""}, textes=[("import cotes_aile as G, tolerie as T, formes as FO, atlas as AT\n", "import cotes_aile as G, tolerie as T, formes as FO, atlas as AT, rubans as RB\n"),
  ("    add(corps(), \"CORPS\",", "    co = corps(); L.append(dict(p=tole_volet(co), nom=\"TOLE_VOLET\", os_=\"VOLET\", libelle=\"Joints de l'extrados du volet, près de ses deux bouts\", ref=\"[M] photos DGA et N2PD\", eclate=(0, 3, -14), atlas=\"H\", ouvert=1, niv=1))\n    add(co, \"CORPS\",")], essai=essai)

# -*- coding: utf-8 -*-
"""mouvements.py (Python de l'atelier, sans Blender) : axes, pivots et positions de chaque noeud mobile, des deux cotes, dans H. Ecrit travail/mouvements.json, que monte.py donne au socle."""
import json, math, re
from construire import *
from construire import _rigide, rigide_masque as RG


def liste():
    O = []
    def vecteur(a, c): return np.asarray(a, float) * np.array([c, 1, 1.0])
    def met(noms, genre, axe, pivot, pos, rappel=False, vrai=False):
        """axe et pivot dans S (siege gauche). Une rotation vue dans un miroir change de sens ; vrai : axe donne tel quel (sens de lecture identique des deux cotes)."""
        for i, c in enumerate((1, -1)): a = vecteur(axe, c) * (c if genre == "rotation" and not vrai else 1); O.append(dict(noeud=noms[i], genre=genre, axe=a.tolist(), pivot=vers_H(np.asarray(pivot, float), c).tolist(), positions=pos, rappel=rappel))
    d = lambda n: (n, re.sub(r"_01(?=$|_[A-Z])", "_02", n)); X = (1, 0, 0)
    met(d("SIE_005_01"), "translation", (0, 0, 1), (0, -393, 95), {"recule": -125, "repos": 0, "avance": 70})
    met(d("SIE_005_01_ASSISE"), "translation", (0, 1, 0), (0, -203, 140), {"descend": -15, "repos": 0, "monte": 25})
    met(d("SIE_005_01_DOSSIER"), "rotation", (-1, 0, 0), PIV, {"repos": 0, "dossier incline": 15}); BT = np.mean([np.array(REP["sangles"][k][1][0]) for k in ("harnais_e", "harnais_a")], 0); met(d("SIE_013_01_HARNAIS"), "rotation", (-1, 0, 0), BT, {"repos": 0, "dossier incline": 13.5})
    met(d("SIE_006_01"), "rotation", X, CH, {"releve": 0, "baisse": 98})
    oi, ni = map(np.array, REP["chauffage"]); Mi = cadre_S(oi, (1, 0, 0), z=ni); met(d("SIE_001_01"), "rotation", Mi[:3, 1], oi + ni * 3.0, {"LOW": 7, "OFF": 0, "HI": -7}, vrai=True)
    met(d("SIE_002_01"), "rotation", (-1, 0, 0), (0, -341, 286.5), {"bloquee": 0, "tiree": 7}, True); met(d("SIE_003_01"), "rotation", (-1, 0, 0), (-215.2, -262, 170), {"bloquee": 0, "tiree": 20}, True); met(d("SIE_004_01"), "rotation", (-1, 0, 0), (-225.2, -182, 26), {"bloquee": 0, "tiree": 20}, True)
    met(d("SIE_012_01"), "rotation", REP["boucle_n"], REP["boucle"], {"fermee": 0, "tournee": 45}, vrai=True)
    m = lambda n: (n + "_02", n + "_01"); ax = lambda M, v: M[:3, :3] @ np.array(v, float)
    for i, sg in enumerate((1, -1)): M = RG(MQ._M(150, sg * AIL, 20)); met(("SIE_016_0%d" % (i + 3), "SIE_016_0%d" % (i + 1)), "rotation", ax(M, (0, 0, 1)), M[:3, 3], {"relachees": 0, "pincees": 3.4 * sg}, True)
    k = math.degrees(math.atan(1 / 36)); M = RG(MQ._M(146, 16.5, 36 + 26 / 36 + .12, -k)); met(m("SIE_017"), "translation", ax(M, (-1, 0, 0)), M[:3, 3], {"N": 0, "100 %": 5})
    M = RG(MQ._M(122, -8, 36.18, -k)); met(m("SIE_018"), "rotation", ax(M, (0, 0, 1)), M[:3, 3], {"normal": 0, "EMERGENCY": -60}, vrai=True); M = RG(MQ._M(122, -8, 37.65, -k)); met(m("SIE_019"), "translation", ax(M, (0, 0, -1)), M[:3, 3], {"relache": 0, "presse": 1.2}, True)
    M = RG(MQ._M(76, 0, 31)); met(m("SIE_020"), "translation", ax(M, (1, 0, 0)), M[:3, 3], {"ferme": 0, "ouvert": 6}); M = _rigide(MQ.temoin()[2]); met(m("SIE_021"), "translation", ax(M, (0, 0, 1)), M[:3, 3], {"transparent": 0, "rouge": 9.2}); M = _rigide(MQ.pose_boite_bruit() @ tra(0, 5, 13.15)); met(m("SIE_022"), "translation", ax(M, (0, 1, 0)), M[:3, 3], {"OFF": 0, "ON": 6})
    return O


if __name__ == "__main__":
    O = liste(); json.dump(O, open(T + "mouvements.json", "w", encoding="utf8"), indent=0); print(len(O), "mouvements")
    for o in O[::1]: print("%-22s %-11s axe %s pivot %s %s" % (o["noeud"], o["genre"], np.round(o["axe"], 3), np.round(o["pivot"], 2), o["positions"]))

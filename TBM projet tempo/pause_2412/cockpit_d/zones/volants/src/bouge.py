# -*- coding: utf-8 -*-
"""Mouvements et butees de la zone, dans H (pouces, mm, degres). La position 0 est la forme livree."""
from atelier import *
import pieces as P, repere as R
from cotes import *
def mouvements():
    P.MOUVEMENTS.clear(); mm = lambda v: np.asarray(v, float) / 25.4; O = lambda k: np.array([k * XV, YV, AV]); m = lambda v, k, s=1: np.asarray(v, float) * [k * s, 1, 1]
    for k, c, v, L in ((1, "VOL_001_COLONNE", "VOL_001", dict(TRIM="VOL_002", DISC="VOL_003", CWS="VOL_004", PTT="VOL_005", COM2="VOL_006", CHECK="VOL_007", IDENT="VOL_009", TIMER="VOL_010", PINCE="VOL_011")), (-1, "VOL_012_COLONNE", "VOL_012", dict(TRIM="VOL_013", DISC="VOL_014", CWS="VOL_015", PTT="VOL_016", COM2="VOL_017", CHECK="VOL_018", IDENT="VOL_020", TIMER="VOL_021", PINCE="VOL_022"))):
        o = O(k); P.note_mouvement(c, "translation", AXE, o, {"tiré": -TIRE, "neutre": 0, "poussé": POUSSE}, True); P.note_mouvement(v, "rotation", AXE, o, {"gauche": -ROULIS, "neutre": 0, "droite": ROULIS}, True)
        for nom, (ce, n, _), s, e in (("DISC", DISC, 1, 1.4), ("CWS", CWS, 1, 1.0), ("CHECK", CHECK, -1, 1.4), ("IDENT", DISC, -1, 1.4), ("TIMER", CWS, -1, 1.0)): P.note_mouvement(L[nom], "translation", m(n, k, s), o + mm(m(ce, k, s)), {"relâché": 0, "pressé": -e}, True)
        ce, n, _ = TRIM; p = o + mm(m(ce, k)); x = np.array([1., 0, 0]); u = np.cross(m(n, k), -x); u *= np.sign(u[1])
        P.note_mouvement(L["TRIM"], "rotation", x, p, {"NOSE UP": -7, "neutre": 0, "NOSE DOWN": 7}, True); P.note_mouvement(L["TRIM"], "rotation", u, p, {"Y L": -7, "neutre": 0, "Y R": 7}, True)
        for nom, s in (("PTT", 1), ("COM2", -1)):
            from construit import loc, GA_C, GA_N, tr
            L_ = loc(m(GA_C, 1, s), m(GA_N, 1, s), (1, 0, 0)) @ tr(0, 8.2, 0); a = L_[:3, 0]; q = L_[:3, 3]
            if k < 0: a = -(a * [-1, 1, 1]); q = q * [-1, 1, 1]
            P.note_mouvement(L[nom], "rotation", a, o + mm(q), {"relâchée": 0, "pressée": 4}, True)
        from construit import MB, PIN
        q = (MB @ np.r_[PIN, 1])[:3]; P.note_mouvement(L["PINCE"], "rotation", (-1, 0, 0), o + mm(q * [k, 1, 1]), {"fermée": 0, "ouverte": 12}, True)
    for a, b, x in (("PAL_001", "PAL_002", PX + PDX), ("PAL_003", "PAL_004", PX - PDX), ("PAL_006", "PAL_007", -PX + PDX), ("PAL_008", "PAL_009", -PX - PDX)):
        P.note_mouvement(a, "rotation", (-1, 0, 0), (x, *PIVOT), {"reculée": -PAL, "neutre": 0, "avancée": PAL}, True); P.note_mouvement(b, "rotation", (1, 0, 0), (x, PY, PA), {"relâchée": 0, "freinée": FREIN}, True)
    F = json.load(open(os.path.join(D, "zones", "volants", "travail", "creux.json")))
    for k, n in ((1, "PAL_005"), (-1, "PAL_010")): f = F[str(k)]; P.note_mouvement(n, "rotation", np.array(f["axe"]) * k, f["point"], {"bloquée": 0, "libérée": 20}, True)
    return P.ecrit_mouvements("volants")

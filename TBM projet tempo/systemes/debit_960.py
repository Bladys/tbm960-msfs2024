# -*- coding: utf-8 -*-
"""Debit de carburant du vrai avion (25/12/2026). La loi du jeu relie Ng et debit par un logarithme tenu a ses deux bouts : juste a pleine puissance, 80 lb/h au ralenti au sol pour 147 sur le film.
Ici le moteur du jeu ne change pas : on calcule le debit qu'il devrait avoir (droites du manuel 5.11 au-dessus de 25 % de puissance [O], film au ralenti [M], entre les deux une droite [E]), les ecrans le montrent, et la difference est prise dans les reservoirs.
python debit_960.py : compare la formule aux points mesures en vol."""
import math
# altitude-pression (ft) -> droites du manuel, gal/h = A + B x puissance %
AL, A_, B_ = [0, 5000, 10000, 15000, 20000, 24000, 28000, 31000], [35.3, 30.6, 26.8, 23.3, 18.9, 15.4, 11.9, 9.6], [.532, .508, .488, .492, .5, .517, .54, .56]
pr = lambda h: 1013.25 * (1 - 6.87559e-6 * h) ** 5.25588
TABLES = {"FF_A": [(round(pr(h), 1), a) for h, a in zip(AL, A_)][::-1], "FF_B": [(round(pr(h), 1), b) for h, b in zip(AL, B_)][::-1]}
DEBIT = """
dt = min(max(A_TEMPS - L_SYS_T_FF, 0), 1)
L_SYS_T_FF = A_TEMPS
pu = max(0, A_COUPLE / 24.42 * A_NP / 1925)
fa = T(A_PAMB, "FF_A")
fb = T(A_PAMB, "FF_B")
bas = 21.94 * fa / 35.3
haut = fa + 25 * fb
vrai = fa + pu * fb if pu >= 25 else bas + (haut - bas) * max(0, pu - 1.7) / 23.3
k = min(2, max(0.75, vrai / max(A_DEBIT, 5))) if (A_FEU and A_N1C >= 57) else 1
if L_SYS_FF_K < 0.1:
    L_SYS_FF_K = k
L_SYS_FF_K += (k - L_SYS_FF_K) * (1 - exp(-dt / 3))
L_DEBIT_GPH = A_DEBIT * L_SYS_FF_K
L_SYS_FF_DU += A_DEBIT * (L_SYS_FF_K - 1) * dt / 3600
if abs(L_SYS_FF_DU) > 0.01 and max(A_RES_G, A_RES_D) > 0.5:
    if A_RES_G >= A_RES_D:
        A_POSE_G = A_RES_G + 4.5 - L_SYS_FF_DU
    else:
        A_POSE_D = A_RES_D + 4.5 - L_SYS_FF_DU
    L_SYS_FF_DU = 0
"""
SIM = {"DEBIT": "(A:ENG FUEL FLOW GPH:1, gallons per hour)", "RES_G": "(A:FUELSYSTEM TANK QUANTITY:1, gallons)", "RES_D": "(A:FUELSYSTEM TANK QUANTITY:2, gallons)"}
ECRIT = {"POSE_G": "(&gt;A:FUELSYSTEM TANK QUANTITY:1, gallons)", "POSE_D": "(&gt;A:FUELSYSTEM TANK QUANTITY:2, gallons)"}
if __name__ == "__main__":
    import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/systemes"); import rpnc, source
    rpnc.TABLES.update(source.TABLES); rpnc.TABLES.update(TABLES); S = dict(source.SIM, **SIM); r = rpnc.Rpnc(S, dict(source.ECRIT, **ECRIT)); t = r.traduit(DEBIT); print(len(t), "signes,", len(r.reg), "registres")
    co = compile(DEBIT, "d", "exec")
    def essai(h, tq, np_, ff, n=60, res=(100., 90.)):
        m = rpnc.Monde(S, A_TEMPS=100., A_COUPLE=tq * 24.42, A_NP=np_, A_PAMB=pr(h), A_DEBIT=ff / 6.7, A_FEU=1, A_N1C=60, A_RES_G=res[0], A_RES_D=res[1], A_POSE_G=0, A_POSE_D=0); tot = 0
        for i in range(n * 5):
            m["A_TEMPS"] += .2; m["A_POSE_G"] = m["A_POSE_D"] = 0; m.tourne(co)
            for c, p in (("A_RES_G", "A_POSE_G"), ("A_RES_D", "A_POSE_D")):
                if m[p]: tot += m[c] - (m[p] - 4.5); m[c] = m[p] - 4.5
        return m["L_DEBIT_GPH"] * 6.7, tot * 6.7 / n * 3600
    for nom, h, tq, np_, ff, v in [("ralenti au sol", 0, 2.9, 1114, 80, 147), ("vol ralenti 5 000", 5000, 1.9, 1900, 140, None), ("finale 5 000", 5000, 24.3, 1925, 297, 286), ("lent 5 000", 5000, 10.3, 1900, 194, None), ("120 kt 10 000", 10000, 25, 1925, 287, 259), ("eco 5 000", 5000, 43.8, 1925, 370, 354), ("eco 20 000", 20000, 55.3, 1925, 339, 312), ("maxi 5 000", 5000, 100, 1925, 536, 545), ("maxi 28 000", 28000, 97.4, 1925, 424, 432), ("decollage", 0, 100, 1925, 591, 593)]:
        a, d = essai(h, tq, np_, ff); print("%-20s jeu %4.0f  corrige %4.0f  vrai %-5s  pris en plus dans les reservoirs %+5.0f lb/h (attendu %+5.0f)" % (nom, ff, a, v or "?", d, a - ff))

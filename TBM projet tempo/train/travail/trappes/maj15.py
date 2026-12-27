# -*- coding: utf-8 -*-
"""Lattes : section, bout avant arrondi, vis plus petites et plus serrees, relues sur 09_70ynwe, 10_abylut, kf8zad, z1ljcq, kg2lec. Charniere avant ramenee a la longueur de sa lame (2,5 in). Epaulement du plateau gauche."""
import io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:150]); s=s.replace(a,b)
# --- lattes
ech("LATTES = [(-47.47, -62.65), (-66.72, -73.90), (-74.10, -81.27)]                # la latte est coupee devant chaque charniere, et une fois au milieu de son troncon arriere [V]",
    "LATTES = [(-47.70, -62.65), (-66.72, -73.40), (-73.50, -81.27)]                # la latte est coupee devant chaque charniere, et une fois au milieu de son troncon arriere [V]")
ech("VIS_LATTE = [[A0 - b for b in (2.62, 3.95, 5.39, 6.83, 8.27, 9.71, 11.15, 12.59, 14.03, 15.47, 16.90)], list(np.linspace(-67.15, -73.45, 6)), list(np.linspace(-74.55, -80.80, 6))]",
    "VIS_LATTE = [np.linspace(-48.00, -62.36, 15), np.linspace(-67.05, -73.10, 6), np.linspace(-73.80, -80.87, 6)]          # pas de 1,03 devant (mesure 1,02 a 1,07 sur le 960 et 1,05 sur un 900), 1,21 puis 1,41 derriere [P] [V]")
a=s.index("    P = []; S_ = lambda um, vm, z: [(x, y, z) for x, y in ((.285, .225)"); b=s.index("    for i, (a0, a1) in enumerate(LATTES):",a)
s=s[:a]+'''    P = []; S_ = lambda um, vm, z: [(x, y, z) for x, y in ((.285, .170), (um, .170), (um, .200), (um - .015, .215), (.42, .215), (.365, .228), (.330, .262), (.314, .31), (.262 + (.505 - vm) * .35, vm - .014), (.248 + (.505 - vm) * .35, vm), (.222 + (.505 - vm) * .35, vm), (.208 + (.505 - vm) * .35, vm - .014), (.256, .28), (.262, .20))]          # aile penchee sur le joint, conge entre les deux ailes [P]
'''+s[b:]
ech("av = [(.80, .49, 0)] if i == 2 else [(.62, .465, 0), (.74, .483, .05), (.80, .49, .16)]; ar = [(.80, .49, .16), (.74, .483, .05), (.62, .465, 0)]; n = max(1, math.ceil((z0 - z1) / 9.0))",
    "av = [(.88, .505, 0)] if i == 2 else [(.66, .475, 0), (.80, .496, .05), (.88, .505, .21)]; ar = [(.88, .505, .21), (.80, .496, .05), (.66, .475, 0)]; n = max(1, math.ceil((z0 - z1) / 9.0))")
ech("[S_(.80, .49, z0 + (z1 - z0) * t / n) for t in range(1, n)]","[S_(.88, .505, z0 + (z1 - z0) * t / n) for t in range(1, n)]")
ech("for a in VIS_LATTE[i]: P.append(pose(vis(), c, a, at=(.57, 0, .285)))","for a in VIS_LATTE[i]: P.append(pose(vis(.092, .062, 7, \"acier_sombre\"), c, float(a), at=(.51, 0, .215)))          # petites, ternes, pas dorees comme celles de la lame avant [P]")
# --- semelle du joint : sous la latte, visible seulement devant son bout avant
ech("enumerate(((-47.81, -62.65),) + tuple(LATTES[1:]))","enumerate(((-47.56, -62.65),) + tuple(LATTES[1:]))")
ech("S_ = lambda um, z: [(0.03, .12, z), (um, .12, z), (um, .238, z), (0.03, .238, z)]","S_ = lambda um, z: [(0.03, .12, z), (um, .12, z), (um, .178, z), (0.03, .27, z)]")
ech("[S_(.70, z0), S_(.82, z0 - .07), S_(.86, z0 - .18), S_(.86, (z0 + z1) / 2), S_(.86, z1 + .18), S_(.82, z1 + .07), S_(.70, z1)]","[S_(.70, z0), S_(.82, z0 - .08), S_(.85, z0 - .22), S_(.85, (z0 + z1) / 2), S_(.85, z1 + .22), S_(.80, z1 + .08), S_(.68, z1)]")
# --- charniere avant : 2,5 in, comme sa lame
ech("CH = [tuple(A0 - (A0 - A9) * f for f in h) for h in K.CHARNIERES]             # bouts avant et arriere des trois charnieres",
    "CH = [tuple(A0 - (A0 - A9) * f for f in h) for h in K.CHARNIERES]; CH[0] = (A0, A0 - 2.50)             # bouts avant et arriere des trois charnieres ; celle de l'avant s'arrete avec sa lame, 2,5 in et non 3,1 comme dans les cotes [P] [V]")
ech("for b0, b1 in partage(3.12, H_NOEUD[0])[0]: A(peint(extrusion(q, -min(b1, 3.09), -max(b0, .045), fin=LAQUE, fin_cote=NOIR)","for b0, b1 in partage(CH[0][0] - CH[0][1], H_NOEUD[0])[0]: A(peint(extrusion(q, -b1, -max(b0, .045), fin=LAQUE, fin_cote=NOIR)")
ech("H_NOEUD, R_NOEUD = (.28, .30, .30), (.17, .18, .18)","H_NOEUD, R_NOEUD = (.32, .30, .30), (.17, .18, .18)")
ech("(-48.12, .21, -48.17, 1, 0), (-48.22, .03, -48.17, 1, 0)]","(-47.60, .21, -47.65, 1, 0), (-47.70, .03, -47.65, 1, 0)]")
# --- plateau gauche : plat jusqu'a un epaulement doux, puis pente vers le creux du phare
ech("np.interp(-a, [47.22, 49.35, 51.30, 60.70, 61.70], [.64, .52, .40, .40, .62])       # a gauche, le plateau descend de la crete du nez jusqu'au creux du phare, puis remonte ; a droite, petite marche sur l'arriere [P] [V]",
    "np.interp(-a, [47.22, 49.45, 51.40, 60.70, 61.70], [.64, .625, .40, .40, .62])       # a gauche, epaulement doux puis pente vers le creux du phare ; a droite, petite marche sur l'arriere [P] [V]")
ech("((-49.35, -51.30, -60.70, -61.70) if c > 0 else (-51.0, -57.0))","((-49.45, -51.40, -60.70, -61.70) if c > 0 else (-51.0, -57.0))")
ech("[51.35 if c > 0 else 57.05, 61.75, 71.85, 80.75]","[51.45 if c > 0 else 57.05, 61.75, 71.85, 80.75]")
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))

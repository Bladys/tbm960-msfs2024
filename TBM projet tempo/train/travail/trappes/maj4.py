# -*- coding: utf-8 -*-
import re, io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
def fonction(nom,texte):
    global s
    m=re.search(r"^def %s\(.*?(?=^(?:def |# -----|[A-Z_]+\b.* = ))"%nom,s,re.S|re.M); assert m,nom; s=s[:m.start()]+texte.strip("\n")+"\n\n\n"+s[m.end():]
# panneau : rampe du bord libre plus large, plateau avant
ech("[1.16, .90, .90, 1.16, 1.16, 2.32]); r1 = np.interp(-a, X, [1.60, 1.12, 1.12, 1.60, 1.60, 2.72])","[1.15, .90, .90, 1.15, 1.15, 2.32]); r1 = np.interp(-a, X, [1.56, 1.12, 1.12, 1.56, 1.56, 2.72])")
ech("[76.55, 76.85], [.72, .64]) if c < 0 else np.interp(-a, [50.95, 51.30, 60.70, 61.70], [.58, .40, .40, .62])","[76.55, 76.85], [.70, .63]) if c < 0 else np.interp(-a, [50.95, 51.30, 60.70, 61.70], [.61, .40, .40, .62])")
ech("e2, p2 = uf - 1.45, uf - .72","e2, p2 = uf - 1.52, uf - .63")
ech("CREUX = .046 ","CREUX = .058 ")
ech("d_ * f * min(1.0, (e - .03) / .13)","d_ * f * min(1.0, (e - .02) / .10)")
# lame de porte avant, cordon
ech("adouci([(.20, -.062), (1.0, -.062), (1.03, -.30), (1.03, -2.72), (.20, -2.72)], [0, 0, .1, .10, 0], 45)","adouci([(.20, -.062), (.94, -.062), (.96, -.30), (.96, -2.50), (.20, -2.50)], [0, 0, .1, .10, 0], 45)")
ech("A0, at=(.55, -x, .172))","A0, at=(.61, -x, .172))")
a=s.index("    S_ = lambda f, z: [(1.00, .12, z)"); b=s.index("    # milieu et arriere : lame affleurante")
s=s[:a]+'''    S_ = lambda u1, h, z: [(.93, .12, z), (.93, .143 + h, z), (.965, .143 + h, z), (.58 * u1 + .42 * .965, .143 + .62 * h, z), (u1, .1425, z), (u1, .12, z)]
    A(voile([S_(1.05, .004, -.030), S_(1.26, .016, -.075), S_(1.235, .026, -.36), S_(1.17, .028, -1.0), S_(1.145, .028, -2.20), S_(1.08, .018, -2.44), S_(1.00, .004, -2.54)], "mastic_creme"), A0, "UVD")          # cordon creme lisse au pied de la lame, plus large contre le crochet [P]
    A(balaye(np.array([(1.155, .149, -.10), (1.135, .154, -.40), (1.098, .1555, -1.0), (1.085, .1555, -2.20)]), .008, 4, "mastic_noir"), A0, "UVD")
'''+s[b:]
# lames fixes avant, dissymetriques
ech('''q = [(-.34, .205), (-.34, ht - .15), (-.49, ht), (-2.42, ht), (-2.10, .52), (-2.18, .36), (-2.95, .36), (-2.95, .205)]          # bord arriere en biais, pied plus long [P]''',
'''q = [(-.34, .205), (-.34, ht - .15), (-.49, ht)] + ([(-2.62, ht), (-2.16, .50), (-2.24, .38)] if c > 0 else [(-2.24, ht), (-2.36, .52), (-2.48, .38)]) + [(-2.95, .38), (-2.95, .205)]          # bord arriere en biais a gauche, presque droit a droite ; pied plus long [P]''')
# latte et joint
ech('''S_ = lambda um, vm, z: [(x, y, z) for x, y in ((.165, .20), (um, .20), (um, .25), (um - .02, .27), (.285, .27), (.250, .28), (.232, .31), (.225, .35), (.225, vm - .015), (.21, vm), (.18, vm), (.165, vm - .015))]''',
'''S_ = lambda um, vm, z: [(x, y, z) for x, y in ((.285, .225), (um, .225), (um, .265), (um - .02, .285), (.385, .285), (.350, .294), (.328, .318), (.316, .35), (.266 + (.49 - vm) * .35, vm - .014), (.250 + (.49 - vm) * .35, vm), (.226 + (.49 - vm) * .35, vm), (.214 + (.49 - vm) * .35, vm - .014), (.262, .32), (.268, .255))]          # aile penchee sur le joint [P]''')
ech("av = [(.80, .55, 0)] if i == 2 else [(.60, .47, 0), (.72, .53, .05), (.80, .55, .16)]; ar = [(.80, .55, .16), (.72, .53, .05), (.60, .47, 0)]","av = [(.80, .49, 0)] if i == 2 else [(.62, .465, 0), (.74, .483, .05), (.80, .49, .16)]; ar = [(.80, .49, .16), (.74, .483, .05), (.62, .465, 0)]")
ech("[S_(.80, .55, z0 + (z1 - z0) * t / n) for t in range(1, n)]","[S_(.80, .49, z0 + (z1 - z0) * t / n) for t in range(1, n)]")
ech("pose(vis(), c, a, at=(.52, 0, .27))","pose(vis(), c, a, at=(.57, 0, .285))")
ech("(.045 + r * math.cos(2 * math.pi * i / n), .372 + r * math.sin(2 * math.pi * i / n), z)","(.085 + r * math.cos(2 * math.pi * i / n), .385 + r * math.sin(2 * math.pi * i / n), z)")
ech("math.hypot(x - .045, y - .372) < .13","math.hypot(x - .085, y - .385) < .13")
ech("[(0.0, .12, z), (um, .12, z), (um, .215, z), (0.0, .215, z)]","[(0.03, .12, z), (um, .12, z), (um, .238, z), (0.03, .238, z)]")
# equerre
fonction("equerre",'''
def equerre():
    """Equerre blanche du coin avant droit : plaque en travers, percee d'une lumiere cernee de jaune, retour le long de l'avion avec son gros boulon dore ; devant elle, un boulon dore pend a une patte de la lame fixe [P]. Rien de semblable a gauche sur la photo."""
    P = []; A = lambda p, ordre="UVD", at=(0, 0, 0): P.append(pose(p, -1, A0, ordre, at, False)); lum = [(float(x), float(y)) for x, y in enveloppe([(.03, 1.44, .068), (.27, 1.325, .055)], 12)]
    A(bloc([(-.05, .93), (.09, .67), (.24, .595), (.34, .42), (.455, .42), (.455, 1.80), (.36, 1.90), (-.05, 1.90)], -3.44, -3.36, c=.02, fin=BLANC, trous=[lum])); A(bloc([(-.045, 1.29), (.43, 1.19), (.43, 1.86), (-.045, 1.86)], -3.37, -3.337, c=.008, fin="cadmium_jaune", trous=[lum]))
    A(bloc([(-3.385, .42), (-3.90, .42), (-4.06, .58), (-4.06, 1.76), (-3.92, 1.90), (-3.385, 1.90)], .39, .455, c=.02, fin=BLANC), "DVU"); A(boulon(.33, .17, .085, .16, "cadmium_jaune", .195, "visserie"), "DVU", (-3.74, .75, .455))
    A(bloc([(.01, -1.85), (.01, -2.26), (.05, -2.38), (.11, -2.38), (.155, -2.30), (.155, -1.95)], 1.05, 1.11, c=.015, fin=BLANC), "UDV"); T = (.045, -2.23, 0)
    A(hexa(.165, .19).T(rot("X", 180)), "UDV", (T[0], T[1], .755)); A(revolution([(.75, 0), (.75, .072), (1.06, .072), (1.06, 0)], 9, BRUNI) + revolution([(1.02, 0), (1.02, .11), (1.052, .11), (1.052, 0)], 10, "cadmium_jaune"), "UDV", T)
    return somme(P)
''')
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ok",len(s))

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

ech("import numpy as np\nfrom geo import *","import numpy as np\nfrom mathutils.geometry import delaunay_2d_cdt\nfrom geo import *")
# ---------------------------------------------------------------- panneau
ech("(66.68","(66.68",0) if False else None
ech('np.interp(-a, X[:4], [h, 1.15, 1.15, h])','np.interp(-a, X[:4], [h, 1.08, 1.08, h])')
ech('''    def passage(a1, a2, fin): return [(a1 + .055, .03, a1, 1, 0), (a1 - .055, .795, a1, 1, 0), (a1 - .18, .975, None, 1, 0), (a2 + .18, .975, None, 1, 0), (a2 + .055, .795, a2, 1, 0), (a2 - .055, .03, a2, 1, fin)]''',
'''    def passage(a1, a2, fin):                                                                             # encoche de la charniere ; deux crans plus etroits laissent passer les bouts de l'axe [V]
        return [(a1 + .24, .03, a1 + .19, 1, 0), (a1 + .12, .155, a1 + .19, 1, 0), (a1 + .03, .155, a1, 1, 0), (a1 - .055, .795, a1, 1, 0), (a1 - .18, .975, None, 1, 0), (a2 + .18, .975, None, 1, 0), (a2 + .055, .795, a2, 1, 0), (a2 - .03, .155, a2, 1, 0), (a2 - .12, .155, a2 - .19, 1, 0), (a2 - .24, .03, a2 - .19, 1, fin)]''')
ech("+ (-78.4, PLI)]","+ (-78.4, PLI + .10, PLI, PLI - .10)]")
ech("(A9, .03, A9 + .58, 0, 1)]","(A9, .03, A9 + .10, 0, 1)]")
ech("U_FENTE if i == ip else U_FENTE - .025","U_FENTE if i <= ip else U_FENTE - .025")
ech("            if k == 1 and i == nl - 1: uk, ak = 1.40, -86.85                                               # coin arriere entaille puis chanfreine [V]\n",
    "            if k == 1 and i == nl - 1: uk = .13                                                            # petit pan coupe au coin arriere\n")
a=s.index("    # alveoles du nid d'abeilles du nez, qui marquent la rampe avant"); b=s.index("    Q = np.array(sommets); ns = len(Q)")
s=s[:a]+'''    # nid d'abeilles qui marque toute la rampe avant, onglets compris : rangs de cuvettes espaces de 0,325 le long du bord, decales d'une demi-maille [P]
    ia = 2; tour = [G[(ia, k)] for k in range(4, 12)] + [G[(ia + 1, k)] for k in range(10, 4, -1)]; (_, a2, v2), (_, a3, v3) = sommets[G[(ia, 7)]], sommets[G[(ia + 1, 7)]]; sl = math.hypot(a2 - a3, v3 - v2); pente = ((v3 - v2) / sl, (a2 - a3) / sl)
    C2 = np.array([((a2 - sommets[j][1]) / (a2 - a3) * sl, sommets[j][0]) for j in tour]); C2 = C2 if aire(C2) > 0 else C2[::-1]; tour = tour if aire([((a2 - sommets[j][1]), sommets[j][0]) for j in tour]) > 0 else tour[::-1]; E2 = np.roll(C2, -1, 0) - C2; E2 /= np.linalg.norm(E2, axis=1, keepdims=True)
    bord_ = lambda x, y: float(np.min(E2[:, 0] * (y - C2[:, 1]) - E2[:, 1] * (x - C2[:, 0]))); pas_u, pas_s = .325, .375; rh = pas_u / 1.5; pts = []
    for j in range(16):
        for m in range(-1, 5):
            sc, uc = .10 + (m + .5 * (j % 2)) * pas_s, C2[:, 1].min() + .12 + j * pas_u; d_ = CREUX * (1 - .34 * ((7 * m + 5 * j + 3 * (c > 0)) % 5) / 4); L_ = [(0, 0, 1.0)] + [(.52 * rh * math.cos(t), .52 * rh * math.sin(t), .5) for t in np.radians(range(30, 390, 60))] + [(rh * math.cos(t), rh * math.sin(t), 0.0) for t in np.radians((30, 90))]
            for dx, dy, f in L_:
                e = bord_(sc + dx, uc + dy)
                if e > .045: pts.append((sc + dx, uc + dy, d_ * f * min(1.0, (e - .03) / .13)))
    base = len(sommets); sommets += [np.array([y, a2 - x * pente[1], v2 + x * pente[0]]) - q * np.array([0, pente[0], pente[1]]) for x, y, q in pts]; no_ = tour + list(range(base, base + len(pts)))
    r_ = delaunay_2d_cdt([tuple(map(float, q)) for q in C2] + [(float(x), float(y)) for x, y, _ in pts], [], [list(range(len(tour)))], 1, 1e-6); NID = [tuple(no_[r_[3][j][0]] for j in f)[::-1] for f in r_[2]]
'''+s[b:]
ech("Q = np.array(sommets); ns = len(Q); plan = Q[:, :2]; F = []; AL = AL.tolist()","Q = np.array(sommets); ns = len(Q); plan = Q[:, :2]; F = list(NID)")
a=s.index("            if i == ia and ka <= k < kb: continue\n"); b=s.index("            coin = 0 if 3 <= k < 6")
s=s[:a]+'''            if i == ia and 4 <= k <= 10:                                                                    # la rampe avant est au nid d'abeilles ; il reste le triangle de chaque onglet
                if k in (4, 10): F.append((q[0], q[2], q[3]) if k == 4 else (q[1], q[2], q[3]))
                continue
'''+s[b:]
ech("    F += [(AL[t][s], AL[t][s + 1], AL[t + 1][s + 1], AL[t + 1][s]) for t in range(nt) for s in range(nu)]\n","")
ech("    dz = [0, .028, .008 + PEAU, LEVRE - .012, LEVRE + .016]; Fc, Uc, Mc = [], [], []; arc, dec = 0.0, 3000.0\n",
    "    dz = [0, .028, .008 + PEAU, LEVRE - .012, LEVRE + .016]; Fc, Uc, Mc = [], [], []; arc, dec = 0.0, 3000.0; fente = {G[(i, 2)] for i in range(ip, nl)} | {G[(i, 'D')] for i in PL if i >= ip}          # les deux levres de la fente sont noires [P]\n")
ech("Mc.append(NOIR if r < 2 else BLANC)","Mc.append(NOIR if r < 2 or (bord[i] in fente and bord[j] in fente) else BLANC)")
ech('LEVRE, PEAU, JEU = .14, .085, .03                                             # levre mince des panneaux, dont peau noire ; demi-jeu entre les deux bords libres [P]',
    'LEVRE, PEAU, JEU = .14, .085, .03                                             # levre mince des panneaux, dont peau noire ; demi-jeu entre les deux bords libres [P]\nCREUX = .070                                                                  # profondeur des cuvettes du nid d\'abeilles du nez [E]')

# ---------------------------------------------------------------- lames de porte, avant
ech('''    A(extrusion([(.10, .090), (.10, .178), (1.01, .178), (.89, .090)], -.075, -.032, fin=LAQUE), A0, "UVD")
    A(bloc(adouci([(.20, -.055), (1.0, -.055), (1.03, -.30), (1.03, -3.06), (.20, -3.06)], [0, 0, .1, .10, 0], 45), .10, .172, c=.018, fin=BLANC), A0)
    for x in (.50, 1.58, 2.66):''','''    A(extrusion([(.17, .045), (.10, .10), (.10, .178), (1.01, .178), (.83, .045)], -.058, -.022, fin=LAQUE), A0, "UVD")
    A(bloc(adouci([(.20, -.062), (1.0, -.062), (1.03, -.30), (1.03, -2.72), (.20, -2.72)], [0, 0, .1, .10, 0], 45), .10, .172, c=.018, fin=BLANC), A0)
    for x in (.50, 1.38, 2.25):''')
a=s.index("    for u in (1.055, 1.084): A(balaye("); b=s.index("    # milieu et arriere : lame affleurante")
s=s[:a]+'''    S_ = lambda f, z: [(1.00, .12, z), (1.00, .14 + .030 * f, z), (1.02 + .025 * f, .14 + .031 * f, z), (1.05 + .12 * f, .143, z), (1.05 + .12 * f, .12, z)]
    A(voile([S_(.25, -.10), S_(.9, -.34), S_(1, -1.4), S_(1, -2.45), S_(.25, -2.76)], "mastic_creme"), A0, "UVD"); A(balaye(np.array([(1.075, .160, -.20), (1.103, .1625, -.60), (1.106, .1625, -1.5), (1.103, .1625, -2.45)]), .008, 4, "mastic_noir"), A0, "UVD")          # cordon creme lisse au pied de la lame, avec son trait sombre [P]
'''+s[b:]

# ---------------------------------------------------------------- lames fixes
ech('''        l = a - a1; r = R_NOEUD[k]; ht = (.95, 1.05 if c > 0 else .78, 1.10)[k]; vt = .42 if k == 2 else .27''','''        l = a - a1; r = R_NOEUD[k]; ht = (1.25, 1.05 if c > 0 else .78, 1.10)[k]; vt = .42 if k == 2 else .27''')
ech('''        if k == 0: q = [(-.34, .205), (-.34, ht - .15), (-.49, ht), (-2.61, ht), (-2.76, ht - .15), (-2.76, .205)]''','''        if k == 0: q = [(-.34, .205), (-.34, ht - .15), (-.49, ht), (-2.42, ht), (-2.10, .52), (-2.18, .36), (-2.95, .36), (-2.95, .205)]          # bord arriere en biais, pied plus long [P]''')
ech("        for x in ((-.66, -2.44), (-.42, .42 - l), (-.24, -3.16))[k]:","        for x in ((-.62, -1.55), (-.42, .42 - l), (-.24, -3.16))[k]:")
ech("at=(x, .62 if ht > .9 else .50, .03))","at=(x, .66 if k == 0 else .62 if ht > .9 else .50, .03))")
ech('''        z0, z1, r = (-.012, -l - .02, .138) if k == 0 else (.13, -l - .16, .12); A(revolution([(z1, 0), (z1, r - .035), (z1 + .035, r), (z0 - .02, r), (z0, r - .02), (z0, 0)], 12 if k == 0 else 10, "acier_poli"), a, "UVD")''',
'''        z0, z1, r = (-.012, -l - .02, .108) if k == 0 else (.13, -l - .16, .12); A(revolution([(z1, 0), (z1, r - .035), (z1 + .035, r), (z0 - .02, r), (z0, r - .02), (z0, 0)], 12 if k == 0 else 10, "acier_nu" if k == 0 else "acier_poli"), a, "UVD")''')

# ---------------------------------------------------------------- lattes, joint
ech("LATTES = [(-47.97, -62.65)","LATTES = [(-47.47, -62.65)")
ech("(3.20, 4.75, 6.28, 7.80, 9.30, 10.82, 12.35, 14.00, 15.46, 16.90)","(2.62, 3.95, 5.39, 6.83, 8.27, 9.71, 11.15, 12.59, 14.03, 15.47, 16.90)")
ech("for a0, a1 in ((-47.86, -62.68), (-66.69, -81.29)):","for a0, a1 in ((-47.33, -62.68), (-66.69, -81.29)):")
ech("enumerate(((-48.14, -62.65),) + tuple(LATTES[1:]))","enumerate(((-47.81, -62.65),) + tuple(LATTES[1:]))")

fonction("poutre",'''
def poutre(c):
    """Rebord fixe pose sur le bord replie du puits, derriere les lames fixes : noir mat devant la cloison (la photo du 960 n'y montre rien de clair), couleur du puits derriere ; plus bas la ou passent les leviers et la bielle de direction [E]."""
    P = []; N, V_ = "interieur_noir", "soute_kaki"
    for a0, a1, h, fin in ((-45.35, -47.10, 1.12, N), (-47.12, -62.55, .72, N), (-62.57, -66.85, 1.06 if c > 0 else .80, N), (-66.87, -70.95, .74, N), (-70.97, -74.95, 1.12, N), (-74.97, -91.5, 1.12, V_)):
        z0, z1 = le_long(c, a0), le_long(c, a1); n = max(1, math.ceil((z0 - z1) / 9.5)); P.append(pose(voile([[(x, y, z0 + (z1 - z0) * t / n) for x, y in ((-.25, .32), (-.13, .32), (-.13, h - .02), (-.15, h), (-.25, h))] for t in range(n + 1)], fin), c, A0, "UVD", ouverte=False))
    return somme(P)
''')
fonction("equerre",'''
def equerre():
    """Equerre blanche du coin avant droit : plaque en travers, percee d'une lumiere cernee de jaune, retour le long de l'avion avec son gros boulon dore ; devant elle, un goujon dore pend a une patte de la lame fixe [P]. Rien de semblable a gauche sur la photo."""
    P = []; A = lambda p, ordre="UVD", at=(0, 0, 0): P.append(pose(p, -1, A0, ordre, at, False)); lum = [(float(x), float(y)) for x, y in enveloppe([(.0, 1.635, .058), (.23, 1.535, .058)], 10)]
    A(bloc([(-.05, 1.10), (.22, .68), (.46, .50), (.46, 1.90), (.36, 2.0), (-.05, 2.0)], -3.64, -3.56, c=.02, fin=BLANC, trous=[lum])); A(bloc([(-.03, 1.50), (.37, 1.38), (.37, 1.96), (-.03, 1.96)], -3.57, -3.535, c=.008, fin="cadmium_jaune", trous=[lum]))
    A(bloc([(-3.58, .50), (-4.06, .50), (-4.24, .66), (-4.24, 1.85), (-4.10, 2.0), (-3.58, 2.0)], .385, .46, c=.02, fin=BLANC), "DVU"); A(boulon(.32, .18, .085, .15, "cadmium_jaune", .20, "visserie"), "DVU", (-3.93, .94, .46))
    A(bloc([(.01, -1.92), (.01, -2.30), (.05, -2.40), (.13, -2.40), (.18, -2.32), (.18, -2.02)], 1.03, 1.09, c=.015, fin=BLANC), "UDV")
    A(revolution([(.55, 0), (.55, .07), (.58, .098), (.76, .098), (.76, .13), (.82, .13), (.82, .098), (1.05, .098), (1.05, 0)], 9, "cadmium_jaune"), "UDV", (.072, -2.27, 0))
    return somme(P)
''')
ech('''        met(equerre(c), "EQUERRE_" + n, "FIXE", "Équerre avant %s, avec son boulon et sa douille dorés" % cote, "[P]", (3 * c, 3, 3), 2)\n''','')
ech('''    met(patin(), "PATIN",''','''    met(equerre(), "EQUERRE_D", "FIXE", "Équerre avant droite, avec sa lumière, son boulon et son goujon dorés", "[P]", (-3, 3, 3), 2)\n    met(patin(), "PATIN",''')

# ---------------------------------------------------------------- ferrure et bielle
a=s.index("    A(bloc(rect(2.38, 1.83, .34, 0, 1.975, 45), 1.10, 1.412"); b=s.index("    X = repere((0, 2.0, 1.80), (1, 0, 0), (0, 0, 1)); A(revolution([(-1.62, 0)")
s=s[:a]+'''    A(bloc(adouci([(-1.15, 1.10), (-.395, 1.10), (-.395, 2.23), (.395, 2.23), (.395, 1.10), (1.15, 1.10), (1.15, 2.85), (-1.15, 2.85)], [.36, .36, 0, 0, .36, .36, .30, .30], 30), 1.00, 1.12, c=.02, fin=BLANC))
    YZ = np.array([[0, 0, 1, 0], [1, 0, 0, 2.0], [0, 1, 0, 0], [0, 0, 0, 1.0]]); pied = [(-.32, 1.105), (-.25, 1.16), (-.22, 1.30), (-.22, 1.99), (.22, 1.99), (.22, 1.30), (.25, 1.16), (.32, 1.105)]          # bossages sur leur pied evase : l'axe est a 1,80 de la peau dans les cotes communes
    for x0, x1 in ((.41, 1.25), (-1.25, -.41)): A(bloc(pied, x0, x1, c=.03, bas=.03, fin=BLANC), YZ)
    for x in (.785, -.785):
        for y in (1.44, 2.52): A(mastic(.25, .05) + hexa(.36, .14, 0, "acier_phosphate") + revolution([(.11, 0), (.11, .10), (.17, .10), (.17, 0)], 6, "acier_phosphate"), tra(x, y, 1.12))
'''+s[b:]
ech("    A(bloc([(-.4375, .14), (.4375, .14), (.4375, .88), (.28, 1.04), (-.28, 1.04), (-.4375, .88)], .10, .28","    A(bloc([(-.39, .14), (.39, .14), (.39, .90), (.25, 1.04), (-.25, 1.04), (-.39, .90)], .10, .28")

# ---------------------------------------------------------------- arbre : leviers alignes sur les bielles, petits leviers plus en avant, vis en appui sur l'axe dore des platines
ech("E_B = np.array([-math.cos(math.radians(10)), math.sin(math.radians(10)), 0]); N_B = np.array([math.sin(math.radians(10)), math.cos(math.radians(10)), 0]); L_B = 1.40; X_B = 3.80          # petits leviers de bout, 10 degres en avant du bras pendant [C]",
    "E_B = np.array([-math.cos(math.radians(20)), math.sin(math.radians(20)), 0]); N_B = np.array([math.sin(math.radians(20)), math.cos(math.radians(20)), 0]); L_B = 1.40; X_B = 3.80          # petits leviers de bout, 20 degres en avant du bras pendant : leur vis de butee repose alors sur l'axe dore des platines (module verin), trappes ouvertes\nOEIL = {c: (-RL * math.cos(math.radians(q)), RL * math.sin(math.radians(q))) for c, q in K._REPOS.items()}          # axe du bout des leviers, trappes ouvertes")
ech("traversant(s * 3.33, -10, .50)","traversant(s * 3.33, -20, .50)")
ech("o = E_B * .80 + [0, 0, s * X_B]","o = E_B * .76 + [0, 0, s * X_B]")
ech("revolution([(-.72, 0), (-.72, .07), (-.68, .10), (-.24, .10), (-.24, 0)], 8, \"acier_phosphate\")","revolution([(-.366, 0), (-.366, .07), (-.336, .10), (-.18, .10), (-.18, 0)], 8, \"acier_phosphate\")")
ech('"train_blanc")).T(M_ARBRE), 40)','"train_blanc")).T(M_ARBRE @ rot("Z", -K._REPOS[-1])), 40)')
ech("    q = [.12, .93, .97, 1.06, 1.22, 1.42, 1.62, 1.78, 1.87, 1.91, 2.7]; ext, inte = [h(d, 0) for d in q], [h(d, e3) for d in q]; libre = [1.60, 1.60] + [1.44 + math.sqrt(.46 ** 2 - (d - 1.42) ** 2) for d in q[2:9]] + [1.47, 1.47]",
    "    q = [.12, .93, .97, 1.06, 1.22, 1.42, 1.62, 1.78, 1.87, 1.91, 2.7]; ext, inte = [h(d, 0) for d in q], [h(d, e3) for d in q]; libre = [1.60, 1.60] + [1.44 + math.sqrt(.46 ** 2 - (d - 1.42) ** 2) for d in q[2:9]] + [1.48, 1.50]")
ech("(h(D - e1, e3)[0] - .03, D - e1)]; libre += [1.47, 1.47]","(h(D - e1, e3)[0] - .03, D - e1)]; libre += [1.61, 1.62]          # le bras du galet passe a x 1,56")
ech("[1.47, 1.51, 1.625, 1.74, 1.78, 1.78, 2.13]","[1.62, 1.625, 1.67, 1.75, 1.78, 1.78, 2.13]")
ech("xm, x1, c=.02, bas=.02, trous=[cercle(-RL, 0, .125, 9)], fin=BRUNI)","xm, x1, c=.02, bas=.02, trous=[cercle(*OEIL[1], .125, 9)], fin=BRUNI)")
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ok",len(s))

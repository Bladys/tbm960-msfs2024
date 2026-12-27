# -*- coding: utf-8 -*-
import re
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_caisse.py"
t=open(F,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
# --- decoupe d'un solide quelconque
r('''    for p, n in plans:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=Vector(p), plane_no=Vector(n), clear_outer=True); bo = [e for e in bm.edges if len(e.link_faces) == 1]
        if bo: bmesh.ops.holes_fill(bm, edges=bo, sides=0)
    return bm


def _tube(R):''','''    return coupe(bm, plans)


def coupe(bm, plans):
    """garde du solide ce qui est du côté intérieur de chaque plan"""
    for p, n in plans:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=Vector(p), plane_no=Vector(n), clear_outer=True); bo = [e for e in bm.edges if len(e.link_faces) == 1]
        if bo: bmesh.ops.holes_fill(bm, edges=bo, sides=0)
    return bm


def _tube(R):''')
# --- contours de la grille
r('''CADRE = [(AILE[1], _g[0][1], 42), (AILE[0], _g[5][1], 0), (AILE[0] - 4, ZB0 + .5, 0), (S_JAMBE, ZB0 + .5, 0), (_g[3][0], _g[3][1], 42), (_g[2][0], _g[2][1], 22), (_g[1][0], _g[1][1], 24)]
OUV = [(_o[0][0], _o[0][1], 26), (_o[5][0], _o[5][1], 12), (_o[4][0], _o[4][1], 10), (_o[3][0], _o[3][1], 42), (_o[2][0], _o[2][1], 16), (_o[1][0], _o[1][1], 18)]''',
'''S_NAPPE = 69.8                                                                    # la bande du bas, la jambe et le cadre de la grille sont une seule tôle noire, sans joint (planche A) ; devant s 70, la bande tourne autour du montant
NAPPE = [(S_NAPPE, ZB0 + .5, 0), (S_JAMBE, ZB0 + .5, 0), (_g[3][0], _g[3][1], 108), (_g[2][0], _g[2][1], 26), (_g[1][0], _g[1][1], 26), (AILE[1], _g[0][1], 88), (AILE[0] + (ZB1 - _g[5][1]) * (AILE[1] - AILE[0]) / (_g[0][1] - _g[5][1]), ZB1, 42), (S_NAPPE, ZB1, 0)]
OUV = [(_o[0][0], _o[0][1], 28), (_o[5][0], _o[5][1], 13), (_o[4][0], _o[4][1], 11), (_o[3][0], _o[3][1], 80), (_o[2][0], _o[2][1], 15), (_o[1][0], _o[1][1], 17)]''')
r("Z_SOUS = Z(1484)  ","Z_SOUS = Z_AR1    ")
r("(_g[3][0] - 8, _g[3][1] + 11, 30)","(_g[3][0] - 8, _g[3][1] + 11, 119)"); r("(_q[1][0] - 1, _q[1][1], 2)","(_q[1][0] - 1, _q[1][1], 82)"); r("(AILE[1] + 16, _g[0][1] - 13, 20)","(AILE[1] + 16, _g[0][1] - 13, 74)")
# --- montants
r("chs = 34.0                                                                    # chanfrein avant : profondeur ramenée de 52 à 34 mm","chs = 30.0                                                                    # chanfrein avant : profondeur ramenée de 52 à 30 mm")
r("zh = Z(1559)","zh = Z(1552)"); r("profondeur du chanfrein 34 mm [E]","profondeur du chanfrein 30 mm [E]")
r('''        sar = lambda z, o: (z, [(LISO, S_AR1 + o), (D - G.CH_AR, S_AR1 + o), (D, S_MAR + o), (D - 24, S_MAR + o - .5), (LISO, S_AR1 + o - 18)])
        ajoute(solide(colonne([sar(z, dos(z) - S_AR1) for z in (ZB0 + .5, Z_AR1, Z(1522))])''','''        sar = lambda z, e: (z, [(LISO, dos(z)), (D - e - G.CH_AR, dos(z)), (D - e, dos(z) - G.CH_AR), (D - 24, dos(z) - G.CH_AR - .5), (LISO, dos(z) - 18)])
        ajoute(solide(colonne([sar(z, e) for z, e in ((ZB0 + .5, 0), (Z_AR1, 0), (Z_AR1 + 21, 11), (Z(1522), 11))])''')
# --- biseau sous le coin arriere, arrondis plus francs
r('''        w = solide(poutre([(D, Z_SOUS + .2), (D - 11, Z_SOUS + 21), (D - 11, Z_CAR + 6), (D - 25, Z_CAR + 6), (D - 25, Z_SOUS + .2)], s0, s1 - 8), BLANC, .05, sg)''','''        w = solide(coupe(poutre([(D - .1, Z_SOUS + .2), (D - 11, Z_SOUS + 21), (D - 11, Z_CAR + 6), (D - 25, Z_CAR + 6), (D - 25, Z_SOUS + .2)], s0, s1 + 9), [plan3((dos(1330) - G.CH_AR - .5, 1330, 0), (dos(1375) - G.CH_AR - .5, 1375, 0), (dos(1375) - G.CH_AR - .5, 1375, 50), (1500, 1300, 0))]), BLANC, .05, sg)''')
r("dalle(c, contour(flanc(sg), sg), -.98)","dalle(c, contour(flanc(sg), sg), -.98, b=.10)"); r("dalle(CG, contour(Pg), -.55)","dalle(CG, contour(Pg), -.55, b=.10)"); r("dalle(CD, contour(P, -1), -.55)","dalle(CD, contour(P, -1), -.55, b=.10)")
# --- joint de porte allege
r("np.linspace(-.35, PI + .35, 8)","np.linspace(-.35, PI + .35, 6)")
# --- verrou : deux barres de la planche C, deux nervures de la planche A
r('''    for z in (za + 36, za + 76): pal.append(dalle(CG, contour(rect(VC[0] + 5, VC[1] - 5, z - 10.5, z + 10.5, 7)), -.24, .13, .12, SATIN))      # deux grosses barres horizontales
    for z in (za + 12, za + 56, za + 95): pal.append(''','''    for z, h, d_ in ((za + 26, 14, .17), (za + 91, 10, .09)): pal.append(dalle(CG, contour(rect(VC[0] + 5, VC[1] - 5, z - h, z + h, 5)), -.24, d_, .15, SATIN))      # deux grosses barres horizontales
    for z in (za + 53, za + 68): pal.append(''')
# --- grille : lames a bord avant epais, barres fines, cadre fondu dans la bande
i=t.index("        c, f = cote(sg); g = [dalle(c, contour(CADRE, sg)"); j=t.index("        ajoute(T.moulure(c, contour(OUV, sg), [(.10, -.20)")
t=t[:i]+'''        c, f = cote(sg); g = []
        for k in range(G.GRILLE_LAMES["nombre"]):                                 # bord avant de la première lame lu à h 1288, puis un pas de 35
            z = Z(1288 - G.GRILLE_LAMES["pas"] * k); C = [(D - .6, z), (D - 1.6, z + 2.8), (D - 4.0, z + 4.0), (D - 20, z + 19), (D - 22.5, z + 19), (D - 6.5, z + 1.5), (D - 6.0, z - 3.2), (D - 1.8, z - 3.2)]; a, b = gau(z + 8) - 14, dro(z + 8) + 14; p = Piece(); n = len(C); V = [H(s, y, l) for s in (a, b) for l, y in C]; u = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(C + C[:1]), axis=0).T))] * m
            p.ajoute(V, [(q, (q + 1) % n, n + (q + 1) % n, n + q) for q in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], [[(a * m, u[q]), (a * m, u[q + 1]), (b * m, u[q + 1]), (b * m, u[q])] for q in range(n)] + [[(200 + l * m, y * m) for l, y in C[::-1]], [(230 + l * m, y * m) for l, y in C]], GRILLE); p.angle = 50.0; g.append(p if sg > 0 else p.T(MIR))
            g[-1].angle = 50.0
        for s in G.GRILLE_LAMES["barres_haut"]: g.append(solide(bloc((s - 2.6, s + 2.6), (_o[2][1] - 9, _o[0][1] + 9), (D - 15, D - 7)), GRILLE, .03, sg))
        b0, b1 = ((_o[5][0] + _o[4][0]) / 2, _o[5][1]), ((gau(_o[3][1]) + _o[3][0]) / 2, _o[3][1]); kb = (b1[0] - b0[0]) / (b1[1] - b0[1]); za_, zb_ = b0[1] - 7, _o[0][1] + 7; xb = lambda z: b0[0] + (z - b0[1]) * kb      # barre du milieu de la jambe, prolongée jusqu'en haut
        g.append(solide(poutre([(xb(za_) - 3.2, za_), (xb(za_) + 3.2, za_), (xb(zb_) + 3.2, zb_), (xb(zb_) - 3.2, zb_)], D - 15, D - 7, "lat"), GRILLE, .03, sg))
        ajoute(fusion(g), "CAISSE_GRILLE_" + let[sg], "Grille latérale en L, côté %s : dix-sept lames inclinées et barres verticales derrière" % mot[sg], "Planches A, B et C ; section des lames [E]", eclate=(13 * sg, 0, -4), densite=1.1)
'''+t[j:]
r("(_q[1][0] + 1, _q[1][1] - 2, 6)], sg), -.55, -.07, .06, NOIR, FOND)","(_q[1][0] + 1, _q[1][1] - 2, 80)], sg), -.55, -.07, .06, NOIR, FOND)")
# --- bande : une seule tole avec le cadre
i=t.index("        c, f = cote(sg); ch = np.array([(LISO, 0)"); j=t.index("    zc = sum(fz) / 2; sf = 942.0")
t=t[:i]+'''        av = np.array([(LISO, 0), (LISO + 5, 0), (D, chs), (D, S_NAPPE + 6)]) * m; q = T.moulure(CH, av, [(-.25, y0), (.10, y0), (.122, y0 + .025), (.122, y1 - .07), (.04, y1), (-.25, y1)], fin=NOIR, ferme=False)
        c, f = cote(sg); ba += [q if sg > 0 else q.T(MIR), dalle(c, contour(NAPPE, sg), -.30, .11, .075, NOIR, trous=[contour(OUV, sg)] + ([contour(rect(*fs, *fz, 11), sg)] if sg > 0 else []))]
    ajoute(fusion(ba), "CAISSE_BANDE", "Tôle noire d'un seul tenant : bande du bas qui tourne autour des montants, jambe et cadre des grilles, poche de la lampe ambre", "Planches A et B ; aile gauche du cadre élargie à 45 mm", eclate=(0, -3, 0))
'''+t[j:]
# --- toit : embouts de charniere a gauche
r('''lb = lambda z: D - (z - (ZTOIT - bz)) * bl / bz; toit.append(solide(poutre([(lb(ZTOIT - bz + .2), ZTOIT - bz + .2), (lb(zi - .3), zi - .3), (D - 22, zi - .3), (D - 22, ZTOIT - bz + .2)], S_CAV1 + 14, S_CAR0 + 6), BLANC, .02, -1))      # à droite, pas de charnière : le biseau descend jusqu'au panneau''',
'''lb = lambda z: D - (z - (ZTOIT - bz)) * bl / bz; pied_ = lambda e: [(lb(ZTOIT - bz + e), ZTOIT - bz + e), (lb(zi - .3), zi - .3), (D - 24, zi - .3), (D - 24, ZTOIT - bz + e)]
    toit.append(solide(poutre(pied_(.2), S_CAV1 - 14, S_CAR0 + 14), BLANC, .02, -1))      # à droite, pas de charnière : le biseau descend jusqu'au panneau
    toit += [solide(poutre(pied_(1.0), a, b), BLANC, .02) for a, b in ((S_CAV1 - 14, S_CAV1 + 25.4), (S_CAR0 - 5.4, S_CAR0 + 14))]      # à gauche, embouts de la charnière, contre les coins noirs''')
# --- coin avant : le nez coiffe le montant
i=t.index("        P = [plan3((0, zr, l1), (900, zr, l1), (0, z1, lt), I), plan3((s0 + 38, z0, l1)"); j=t.index("        ajoute(fusion([solide(bloc((s0, s1), (z0, z1), (l0, l1), P), NOIR, .05, sg), anneau(aa")
t=t[:i]+'''        e = 4.6; zn = Z(1551); fa = lambda z, lat: (pan(z) + (lat - LISO - 5) * chs / (D - LISO - 5) - e, z, lat)      # nez : parallèle au chanfrein du montant, 3 mm devant lui
        P = [plan3((0, zr, l1), (900, zr, l1), (0, z1, lt), I), plan3(fa(1345, LISO), fa(1380, LISO), fa(1345, D), I), plan3((s0 + 31, z0, l1), (s0 + 10, z0 + 6, l1), (s0 - 2, zn, LISO), I), plan3((pan(zn), zn, LISO - .5), (pan(z1), z1, LISO - .5), (pan(zn) + 20, zn, l0), I),
             plan3((s1, zr, l1), (s1 - 18, z1, lt), (s1 - 30, z1, l0), I), plan3((s1, zr, l1), (s1 - 9, z0, l1), (s1, zr, l0), I), plan3((0, z0, 352), (900, z0, 352), (0, ZTOIT - 4, l0), I)]
'''+t[j:].replace("solide(bloc((s0, s1), (z0, z1), (l0, l1), P), NOIR, .05, sg), anneau(aa","solide(bloc((s0 - 30, s1), (z0, z1), (l0, l1), P), NOIR, .05, sg), anneau(aa",1)
r("solide(bloc((s0, 2100), (z0, z1), (l0, l1), P), NOIR, .05, sg)","solide(bloc((s0 - 30, 2100), (z0, z1), (l0, l1), P), NOIR, .05, sg)")
r("bloc((cr[\"languette\"], s0 + 40)","bloc((cr[\"languette\"] - 9, s0 + 40)")
# --- vis moins lourdes
r('def fraisee(d, emp="torx", fin="visserie", n=14)','def fraisee(d, emp="six", fin="visserie", n=10)'); r('def tete(d, fin="visserie", n=16, h=.11)','def tete(d, fin="visserie", n=12, h=.11)'); r('v = [fraisee(9, "torx")','v = [fraisee(9, "torx", n=14)'); r('fraisee(d, "torx", "inox_poli")','fraisee(d, "torx", "inox_poli", 14)')
r('''for s in (S_CAV1 + 4, 1000, S_CAR0 - 4)]) for x in (1, -1))''','''for s in (S_CAV1 + 4, 1000, S_CAR0 - 4)]) for x in (1, -1)); LIGNES.append(dict(genre="joint", largeur=.05, P=[tuple(H(av0, ZTOIT, l)) for l in (-262, 0, 262)]))''')
open(F,"w",encoding="utf-8",newline="\n").write(t); print("ok")

# -*- coding: utf-8 -*-
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/"
F=W+"pieces_gpu_caisse.py"; t=open(F,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]); t=t.replace(a,b)
r("from mathutils import Vector\n","from mathutils import Vector\nfrom mathutils.geometry import tessellate_polygon\n")
# --- anneaux : plaque forgee exacte
i=t.index("def anneau(s, zb, dext, dtrou, lat, sg):"); j=t.index("# ================================================================== pièces\n")
t=t[:i]+'''def plaque(Co, Ci, e, b, M, fin, sg=1):
    """plaque percée d'épaisseur 2e : contour Co et trou Ci (sens direct, pouces, plan local XY de M), faces planes, arêtes arrondies de b des deux côtés"""
    uni = lambda A: A / np.linalg.norm(A, axis=1, keepdims=True); V, N, F, UV = [], [], [], []; h = [e, e - b, b - e, -e]; o = []
    for C, k in ((np.asarray(Co, float), 1), (np.asarray(Ci, float), -1)):
        q = uni(T.decale(C, 1.0) - C) * k; o.append(sum(map(len, V)))
        for i, z in enumerate(h): V.append(np.c_[T.decale(C, -b * k) if i in (0, 3) else C, np.full(len(C), z)]); N.append(np.tile([0, 0, 1.0 if z > 0 else -1.0], (len(C), 1)) if i in (0, 3) else np.c_[q, np.zeros(len(C))])
    V, N = np.concatenate(V), np.concatenate(N); n, k = len(Co), len(Ci)

    def face(f, uv):
        a, c, d = V[f[0]], V[f[1]], V[f[2]]; ok = np.cross(c - a, d - a) @ N[list(f)].sum(0) > 0; f, uv = (f, uv) if ok == (sg > 0) else (f[::-1], uv[::-1]); F.append(tuple(f)); UV.extend(uv)
    for i, x in ((0, 1), (3, -1)):
        id_ = list(range(i * n, i * n + n)) + list(range(o[1] + i * k, o[1] + i * k + k))
        for tri in tessellate_polygon([[Vector(V[q]) for q in id_[:n]], [Vector(V[q]) for q in id_[n:]]]): f = [id_[q] for q in tri]; face(f, [(x * V[q][0] + 20 * i, V[q][1]) for q in f])
    for a0, C, c in ((o[0], np.asarray(Co, float), n), (o[1], np.asarray(Ci, float), k)):
        L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(C, -1, 0) - C, axis=1))]
        for i in range(3):
            y = (0, b * 1.41, b * 1.41 + 2 * (e - b), 2 * e + b)
            for q in range(c): p = (q + 1) % c; face([a0 + i * c + q, a0 + (i + 1) * c + q, a0 + (i + 1) * c + p, a0 + i * c + p], [(100 + a0 + L[q], y[i]), (100 + a0 + L[q], y[i + 1]), (100 + a0 + L[q + 1], y[i + 1]), (100 + a0 + L[q + 1], y[i])])
    S = np.array([sg, 1.0, 1.0]); W = (V @ M[:3, :3].T + M[:3, 3]) * S; Q = (N @ M[:3, :3].T) * S; return T._objet("x", W, F, np.array([Q[v] for f in F for v in f]), np.array(UV), [fin] * len(F))


def anneau(s, zb, dext, dtrou, lat, sg):
    """anneau de levage forgé : plan parallèle à la longueur, côtés droits, faces planes à arêtes rondes, trou un peu ovale, pied évasé posé sur le coin noir"""
    R, r, e = dext / 2 * m, dtrou / 2 * m, .14 * dext * m; zc = zb * m + .30 * dext * m; M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, 0, -1), (0, 1, 0), (1, 0, 0), (lat * m, zc, -s * m)      # X local vers l'arrière, Y vers le haut, Z vers la gauche
    y0 = zb * m - zc - .14; ext = np.array([(R, y0)] + [(R * math.cos(a), R * math.sin(a)) for a in np.linspace(0, PI, 21)] + [(-R, y0)]); tr = np.array([(r * math.cos(a), 1.06 * r * math.sin(a)) for a in np.linspace(0, 2 * PI, 24, endpoint=False)])
    E, L = e / m, R / m; cadre = lambda d: [(lat - E - d, s - L - d), (lat + E + d, s - L - d), (lat + E + d, s + L + d), (lat - E - d, s + L + d)]
    return [plaque(ext, tr, e, .40 * e, M, SATIN, sg), solide(colonne([(zb - 2, cadre(6.5)), (zb + 1.2, cadre(6.5)), (zb + 6.5, cadre(.6))]), SATIN, .03, sg)]


'''+t[j:]
r("anneau(aa[","*anneau(aa["); r("anneau(ar[","*anneau(ar[")
# --- porte : au plus pres des coins noirs
r("ZN = Z_CAV - 3.2 ","ZN = Z_CAV + .8  "); r("(S_CAR0 + 19, Z_CAR, 0), (S_CAR0 + 8, _p[3][1], 0)","(S_CAR0 + 22, Z_CAR, 0), (S_CAR0 + 11, _p[3][1], 0)")
r("(S_CAV1 + 12, _p[3][1], 0), (S_CAV1 - 1, ZN, 5)","(S_CAV1 - 4.8, _p[3][1], 0), (S_CAV1 - 12, ZN, 5)"); r("plan3((s1, zr, l1), (s1 - 9, z0, l1), (s1, zr, l0), I)","plan3((s1, zr, l1), (s1 - 13, z0, l1), (s1, zr, l0), I)")
# --- cuvette du verrou plus haute, palette, vis
r("VZ[0] + 19.0, VZ[1] - 38.0)","VZ[0] + 13.0, VZ[1] - 24.0)")
r("((za + 26, 14, .17), (za + 91, 10, .09))","((za + 21, 17, .17), (za + 110, 11.5, .09))"); r("for z in (za + 53, za + 68)","for z in (za + 59, za + 77)")
r("for a in (VS[0] + 15, VS[1] - 15) for b, d in ((VZ[1] - 17, 9), (VZ[0] + 9.5, 8))","for a in (VS[0] + 12, VS[1] - 12) for b, d in ((VZ[1] - 12, 8.5), (VZ[0] + 6.6, 7.5))")
r("(ENTAILLE[1], VZ[0] + 6, 5), (ENTAILLE[0], VZ[0] + 6, 5)","(ENTAILLE[1], VZ[0] + 6, 0), (ENTAILLE[0], VZ[0] + 6, 0)")
r("(ENTAILLE[0] + 1, bas, 2), (ENTAILLE[0] + 1, VC[3] + 2, 5), (ENTAILLE[1] - 1, VC[3] + 2, 5), (ENTAILLE[1] - 1, bas, 2)","(ENTAILLE[0] + 1, bas, 0), (ENTAILLE[0] + 1, VC[3] + 2, 0), (ENTAILLE[1] - 1, VC[3] + 2, 0), (ENTAILLE[1] - 1, bas, 0)")
# --- aretes plus claires, lisere blanc autour du coin avant
r("contour(flanc(sg), sg), -.98, b=.08)","contour(flanc(sg), sg), -.98, b=.10)")
r('''    ajoute(dalle(CG, contour(Pg), -.55, b=.08), "CAISSE_PORTE_G"''','''    lis = T.moulure(CG, contour([(P[7][0], P[7][1] - .5, 0), P[8], (P[9][0], P[9][1], 0)]), [(-.36, -.03), (-.006, -.20), (-.006, .05), (-.045, .085)], fin=BLANC, ferme=False)      # liseré blanc qui remonte contre le coin noir (planches A et B)
    ajoute(fusion([dalle(CG, contour(Pg), -.55, b=.10), lis]), "CAISSE_PORTE_G"'''); r('dalle(CD, contour(P, -1), -.55, b=.08)','fusion([dalle(CD, contour(P, -1), -.55, b=.10), lis2])')
r("    P = PANNEAU; bas = P[0][1]; Pg","    P = PANNEAU; bas = P[0][1]; lis2 = T.moulure(CG, contour([(P[7][0], P[7][1] - .5, 0), P[8], (P[9][0], P[9][1], 0)]), [(-.36, -.03), (-.006, -.20), (-.006, .05), (-.045, .085)], fin=BLANC, ferme=False).T(MIR); Pg")
r("[(D - .1, Z_SOUS + .2), (D - 11, Z_SOUS + 21), (D - 11, Z_CAR + 6), (D - 25, Z_CAR + 6), (D - 25, Z_SOUS + .2)]","[(D - .51, Z_SOUS - 3), (D - 11, Z_SOUS + 21), (D - 11, Z_CAR + 6), (D - 25, Z_CAR + 6), (D - 25, Z_SOUS - 3)]")
r("(Z_AR1 + 21, 11), (Z(1522), 11)","(Z_AR1 + 21, 11), (Z(1534), 11)")
# --- larmier arriere
r('''    lb = lambda z: D - (z''','''    q = lambda ds, dz: (S_AR1 + ds, Z_AR1 + dz); toit.append(solide(poutre([q(-2.1, -8), q(1, -8), q(1, 6.5), q(-1.2, 10.4), (dos(Z_AR1 + 13) - .8, Z_AR1 + 13), q(-13, 8.9), q(-2.1, 8.9)], -328.5, 328.5, "lat"), BLANC, .03))      # larmier : il recouvre le bord haut du panneau arrière noir (module pupitre)
    lb = lambda z: D - (z''')
# --- languette basse
r('''(ZTOIT - 2, Z(1580)), (LISO - 22, LISO + 6), [plan3((cr["languette"], ZTOIT, 0), (cr["languette"] + 14, Z(1580), 0)''','''(ZTOIT - 2, ZTOIT + 4.5), (LISO - 14, LISO), [plan3((cr["languette"], ZTOIT, 0), (cr["languette"] + 8, ZTOIT + 4.5, 0)''')
# --- domes : reflecteur plus grand, diodes ambre
r("revolution([(.12, 0), (.12, .62), (.34, .50), (.40, .30), (1.10, .26), (1.16, .20), (1.16, 0)], 16,","revolution([(.12, 0), (.12, .84), (.30, .76), (.46, .52), (1.26, .46), (1.40, .32), (1.40, 0)], 16,")
r('revolution([(.50, .265), (.50, .36), (1.02, .36), (1.02, .265)], 12, "lumiere_blanche"','revolution([(.62, .46), (.62, .57), (1.10, .57), (1.10, .455)], 12, "lumiere_ambre"')
# --- fente claire, vis du toit sur rondelle, moins de vis peintes, vis de la bande
r("-.025, .012, .005, FOND)]","-.025, .012, .005, BLANC)]")
r("((0, 1, 4), (1, 2, 2), (6, 7, 3), (8, 9, 2), (9, 10, 2), (10, 0, 2))","((0, 1, 3), (1, 2, 2), (6, 7, 2), (9, 10, 1))")
r('v += [fraisee(11, "six").T(M) for M in reps(CT,','ron = revolution([(-.02, 8.6 * m), (.035, 8.6 * m), (.055, 7.6 * m), (.055, 0)], 14, "joint_noir", seuil=50); v += [(ron + tete(12, "visserie").T(tra(0, 0, .055))).T(M) for M in reps(CT,')
r("    v += [fraisee(5.5, \"croix\", n=10)","    for c in (CG, CD): v += [fraisee(6.5, \"six\", n=8).T(M) for M in reps(c, np.array([(84.0 if c is CG else -84.0, ZB0 + 13)]) * m, .11)]      # petite vis au pied avant de la bande (planche A)\n    v += [fraisee(5.5, \"croix\", n=10)")
open(F,"w",encoding="utf-8",newline="\n").write(t)
g=W+"mouv_gpu_caisse.py"; u=open(g,encoding="utf-8").read(); assert u.count("= 824.0, 6.35, 40.0")==1; open(g,"w",encoding="utf-8",newline="\n").write(u.replace("= 824.0, 6.35, 40.0","= 818.0, 6.35, 40.0")); print("ok")

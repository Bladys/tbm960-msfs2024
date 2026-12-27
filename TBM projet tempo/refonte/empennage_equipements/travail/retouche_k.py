# -*- coding: utf-8 -*-
"""derniere passe de la queue, apres assemble.sh pC..pJ : python retouche_k.py <pieces_fus_empennage.py>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outils")); from remplace import remplace

TRI = '''def tri(p):
    """coupe chaque quadrangle par la diagonale qui laisse les deux triangles les moins effilés, la même à gauche et à droite : les vis et les bandes posées ensuite s'appuient sur les triangles mêmes que le jeu montrera."""
    V = np.asarray(p.v, float); F, U, M = [], [], []

    def forme(q): e = [q[1] - q[0], q[2] - q[1], q[0] - q[2]]; return np.linalg.norm(np.cross(e[0], e[1])) / max(max(float(x @ x) for x in e), 1e-12)
    for f, u, m in zip(p.f, p.uv, p.m):
        if len(f) == 4:
            q = V[list(f)]; a, b = min(forme(q[[0, 1, 2]]), forme(q[[0, 2, 3]])), min(forme(q[[0, 1, 3]]), forme(q[[1, 2, 3]])); c = [tuple(np.round(x[1:], 4)) for x in q]; k = 0 if a > 1.01 * b else 1 if b > 1.01 * a else 0 if min(c[0], c[2]) <= min(c[1], c[3]) else 1
            ref = np.cross(q[2] - q[0], q[3] - q[1]); pli = [sum(max(0.0, -float(np.cross(q[t[1]] - q[t[0]], q[t[2]] - q[t[0]]) @ ref)) for t in z) for z in (((0, 1, 2), (0, 2, 3)), ((0, 1, 3), (1, 2, 3)))]
            if abs(pli[0] - pli[1]) > 1e-3 * float(ref @ ref): k = int(pli[1] < pli[0])                             # quadrangle à coin rentrant : l'autre coupe replierait un triangle par-dessus son voisin
            plan = [abs(x[0]) < 1e-5 for x in q]; k = 1 if plan[0] and plan[2] else 0 if plan[1] and plan[3] else k      # jamais une coupe dans le plan de symétrie : l'autre flanc y aurait la même arête
            for t in ((0, 1, 2), (0, 2, 3)) if k == 0 else ((0, 1, 3), (1, 2, 3)): F.append(tuple(f[i] for i in t)); U.append([u[i] for i in t]); M.append(m)
        elif 4 < len(f) <= 14:                                                       # polygone à plus de quatre coins : la coupe qui ne replie rien, puis la moins effilée (sinon Blender choisit)
            q = V[list(f)]; n = len(f); ref = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, n - 1)); R = float(ref @ ref); X = [abs(x[0]) < 1e-5 for x in q]; C = {(i, i + 1): (0.0, None) for i in range(n - 1)}

            def cout(i, j, l):
                t = np.cross(q[j] - q[i], q[l] - q[i]); return 1e4 * max(0.0, -float(t @ ref)) / max(R, 1e-12) + 1 / max(forme(q[[i, j, l]]), 1e-4) * 1e-2 + sum(1e3 for x, y in ((i, j), (j, l), (i, l)) if (y - x) % n not in (1, n - 1) and X[x] and X[y])
            for d in range(2, n):
                for i in range(n - d): C[i, i + d] = min((C[i, j][0] + C[j, i + d][0] + cout(i, j, i + d), j) for j in range(i + 1, i + d))
            pile = [(0, n - 1)]
            while pile:
                i, l = pile.pop(); j = C[i, l][1]
                if j is not None: F.append((f[i], f[j], f[l])); U.append([u[i], u[j], u[l]]); M.append(m); pile += [(i, j), (j, l)]
        else: F.append(tuple(f)); U.append(list(u)); M.append(m)
    p.f, p.uv, p.m = F, U, M; return p


'''
REG = '''def regulier(P, N, pas):
    """même ligne, points à intervalles égaux d'au plus `pas` pouces, avec leurs normales : un ruban sans tronçon trop court ni bord qui tremble."""
    s = RB.longueurs(P); t = np.linspace(0, s[-1], int(math.ceil(s[-1] / pas)) + 1); return tuple(np.stack([np.interp(t, s, q[:, i]) for i in range(3)], 1) for q in (P, unit(N)))


'''
remplace(sys.argv[1], [
    ("_CB = _tab((-363.6, 9.3), (-371.5, 10.7), (-383, 14.0),", "_CB = _tab((-363.6, 8.92), (-368, 10.10), (-373, 11.41), (-378, 12.71), (-383, 14.0),"),      # dessous sans creux ni bosse : la peau du fuselage y arrive avec la pente .286
    ("    for y0, l in ((48.45, 1.85), (93.3, 1.85)): o = np.array([y0, float(ba_derive(y0))]); s = 2.85 * serre(", "    for y0, l, e in ((48.45, 1.85, 2.85), (94.0, 1.85, 1.95)): o = np.array([y0, float(ba_derive(y0))]); s = e * serre("),
    ("(o + 2.85 * np.asarray(t)[:, None] * v), 6.5, 1.1)", "(o + e * np.asarray(t)[:, None] * v), 6.5, 1.1)"),
    ('def dome(d=.36, h=.10, fin="vis_peinte"):\n    """rivet à tête ronde, peint (base ouverte, noyée)."""', 'def dome(d=.36, h=.10, fin=EXT):\n    """rivet à tête ronde, de la couleur de la tôle (base ouverte, noyée)."""'),
    ("(-.03, r)], 9, fin, seuil=80)", "(-.03, r)], 12, fin, seuil=80)"),
    ('q = [filet((f(W_BRIDE(_UC) + .05, 0), unit(f(W_BRIDE(_UC) + .05, 1.0) - f(W_BRIDE(_UC) + .05, 0))), "mastic_peint")]',
     'u = np.interp(np.linspace(0, len(_UC) - 1, 10 * len(_UC)), np.arange(len(_UC)), _UC); f = coin(u, 0, 0, 0, 0, 0)[0]; g = W_BRIDE(u) + .05; q = [filet(regulier(f(g, 0), f(g, 1.0) - f(g, 0), 1.05), "mastic_peint", cols=2)]'),
    ("def toles(peau):", REG + "def toles(peau):"),
    ("def droit(o, amin=2.0, gain=.97):", TRI + "def droit(o, amin=2.0, gain=.97):"),
    ("_NOR.clear(); q = g(*a); reg[", "_NOR.clear(); q = g(*a); tri(q[0] if isinstance(q, tuple) else q); reg["),
    ('        if mi: L[-1]["p"]["miroir"] = mi ', '        if L[-1]["atlas"] == "Q": L[-1]["p"]["rangement"] = "image"                       # planche rangée d\'après la vraie forme des îlots (atlas.py)\n        if mi: L[-1]["p"]["miroir"] = mi '),
    ("tb = tablier(); d(tb,", "tb = tri(tablier()); d(tb,"),
    ('met("FUSELAGE", "H", filet(flanc_d(y, A_JD(y), c)), ', 'met("FUSELAGE", "H", filet(flanc_d(y, A_JD(y), c), cols=2), '),
    ('def filet(PN, bande="joint_tole", k=1.0, ferme=False, leve=.006):\n    """bande de tôlerie le long de la ligne PN = (points, normales) ; k agrandit ou affine le motif, en long comme en travers."""',
     'def filet(PN, bande="joint_tole", k=1.0, ferme=False, leve=.006, cols=1):\n    """bande de tôlerie le long de la ligne PN = (points, normales) ; k agrandit ou affine le motif, en long comme en travers ; cols = 2 : une arête suit la ligne, pour un joint entre deux pièces."""'),
    ("q = RB.ruban(P / k, N, bande, ferme=ferme, leve=leve / k)", 'q = RB.ruban(P / k, N, bande, section=RB.plat(RB.B[bande]["haut_mm"] * RB.MM, cols) if cols > 1 else None, ferme=ferme, leve=leve / k)'),
    ("s = np.r_[.3 * (1 - cs(np.array([0, 24, 47, 69, 90]))), .52, .76, 1]", "s = np.r_[.3 * (1 - cs(np.array([0, 16, 32, 47, 62, 76, 90]))), .44, .60, .78, 1]"),      # nez du mat du detecteur de givre : rond de pres
    ("""    for l in range(nl):
        k = pres[vi[l]]
        if k: d = R[k] @ N[f[l]]; j = int(np.argmax(d)); C[l], n = (R[k[j]], n + 1) if d[j] > m else (C[l], n)
""", """    aire = np.empty(nf); me.polygons.foreach_get("area", aire); pris = np.zeros(nl, bool); autour = {}
    for l in range(nl):
        k = pres[vi[l]]; autour.setdefault(int(vi[l]), []).append(l)
        if k: d = R[k] @ N[f[l]]; j = int(np.argmax(d)); C[l], pris[l] = (R[k[j]], True) if d[j] > m else (C[l], False)
    for L in autour.values():                                                      # une face un peu trop tournée suit sa voisine presque plane : sinon leur arête commune ferait un pli dans le reflet
        reste = [l for l in L if not pris[l]]; bons = [l for l in L if pris[l]]
        while reste and bons:
            s_, l, b = max((float(N[f[l]] @ N[f[b]]), l, b) for l in reste for b in bons)
            if s_ < .966 or C[b] @ N[f[l]] < .82: break
            C[l] = C[b]; pris[l] = True; reste.remove(l); bons.append(l)
    n = int(pris.sum())
    for L in autour.values():                                                      # deux morceaux de surface presque tangents (arc du nez et flanc) : une seule normale, le reflet passe sans arête
        c = [l for l in L if pris[l]]; cl = []
        for l in c:
            for q in cl:
                if any(C[l] @ C[b] > .9999 for b in q[:1]): q.append(l); break
            else: cl.append([l])
        if len(cl) < 2: continue
        i = 0
        while i < len(cl):
            j = next((j for j in range(i + 1, len(cl)) if C[cl[i][0]] @ C[cl[j][0]] > .9744 and max(float(N[f[u]] @ N[f[v]]) for u in cl[i] for v in cl[j]) > .966), None)
            if j is None: i += 1; continue
            v = sum(aire[f[l]] * C[l] for l in cl[i] + cl[j]); v = v / np.linalg.norm(v); cl[i] += cl.pop(j)
            for l in cl[i]: C[l] = v
"""),
])

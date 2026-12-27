# -*- coding: utf-8 -*-
import os
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/familles.py"; s = open(F, encoding="utf-8").read()
q = "def loft(S, k=2, fin="; assert s.count(q) == 1
s = s.replace(q, '''def couronne(A_, B_, z, fin, devant=True):
    """Bande plate entre deux contours de meme nombre de points, au niveau z ; devant : tournee vers le pilote."""
    n = len(A_); V = [(x, y, z) for x, y in A_] + [(x, y, z) for x, y in B_]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if not devant: F = [f[::-1] for f in F]
    d = 0 if devant else 20000; return Piece().ajoute(V, F, [[(V[i][0] * (1 if devant else -1) + d, V[i][1]) for i in f] for f in F], fin)


def capuchon(l, h, w, hw, z, zb, t, ep, k, haut, fin):
    """Capot en boite : dessus de ep mm perce d'une fenetre w x hw, jupe de t mm d'epaisseur descendant a zb. Pas de paroi epaisse cote charniere : la jupe doit passer devant la touche en s'ouvrant."""
    A = lambda a, b, r: anneau(a, b, max(r, .05), k); e = .4 if not haut else .45; f = .3 if not haut else .35; b = 0 if not haut else .15
    pr = [(0, zb), (0, z - e), (e, z)] if not haut else [(.15, zb), (.04, zb + .04), (0, zb + .15)] + [(e - a, c) for a, c in arrondi(e, z - e, 0, z, 6)]; o = coussin(l, h, 1.1, pr, k, fin, dessus=False)
    fe = [(w + 2 * f, hw + 2 * f, .7 + f, z), (w, hw, .7, z - f)] if not haut else [(w + 2 * f - 2 * f * math.sin(a), hw + 2 * f - 2 * f * math.sin(a), .7 + f - f * math.sin(a), z - f + f * math.cos(a)) for a in np.linspace(0, PI / 2, 6)]; R0 = A(l - 2 * e, h - 2 * e, 1.1 - e)
    d = [[(x, y, c) for x, y in A(a, b_, r)] for a, b_, r, c in fe] + [[(x, y, z - ep) for x, y in A(w, hw, .7)]]; i0, i1 = A(l - 2 * t, h - 2 * t, .5), A(l - 2 * b, h - 2 * b, 1.1 - b)
    return o + couronne(R0, A(fe[0][0], fe[0][1], fe[0][2]), z, fin) + nappe(d, fin, True) + couronne(i0, A(w, hw, .7), z - ep, fin, False) + nappe([[(x, y, z - ep) for x, y in i0], [(x, y, zb) for x, y in i0]], fin, True) + couronne(i1, i0, zb, fin, False)


''' + q)
x0 = "c = anneau(l, h, 1.1, k); f = anneau(w, hw, .7, k); p = dalle(c, [f], e, .4, fin, z, haut)"; assert s.count(x0) == 1; s = s.replace(x0, "p = capuchon(l, h, w, hw, z, zb, 1.0, 2.9, k, haut, fin)")
open(F + ".neuf", "w", encoding="utf-8").write(s); os.replace(F + ".neuf", F)
G = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/serre.py"; t = open(G, encoding="utf-8").read()
y0 = 'ok = np.bincount(I, g, n) > 0; q = (uv - mn[lc]) * s[lc][:, None]; e = (mx - mn) * s[:, None]; num = np.full(n, -1)'; assert t.count(y0) == 1
t = t.replace(y0, 'ok = np.bincount(I, g, n) > 0; e = (mx - mn) * s[:, None]; s = np.where((e.min(1) < 4.5) & (e.max(1) > 40), s * tranches, s); q = (uv - mn[lc]) * s[lc][:, None]; e = (mx - mn) * s[:, None]; num = np.full(n, -1)')
t = t.replace("def range_serre(objs=None, marge=8, taille=4096):", "def range_serre(objs=None, marge=8, taille=4096, tranches=.6):\n    \"\"\"tranches : poids des longs rubans etroits (tranches de tole, au fond des joints de 1,1 mm), qui coutent surtout des marges.\"\"\"")
y1 = "W = np.array(W); k, P = cherche(W, TR, taille, marge)"; assert t.count(y1) == 1
t = t.replace(y1, '''W = np.array(W); k, P = cherche(W, TR, taille, marge); b = (np.ceil(W * k) + marge).prod(1) / taille ** 2; lo, hi = W.min(1), W.max(1); r_ = (lo < 4.5 * tranches + .1) & (hi > 40 * tranches); gr = (~r_) & (W.prod(1) > 1500); pt = (~r_) & (~gr); print("place prise, marges comprises : rubans %d ilots %.0f %%, grands %d ilots %.0f %%, autres %d ilots %.0f %%" % (r_.sum(), 100 * b[r_].sum(), gr.sum(), 100 * b[gr].sum(), pt.sum(), 100 * b[pt].sum()), flush=True)''')
open(G + ".neuf", "w", encoding="utf-8").write(t); os.replace(G + ".neuf", G); print("ok")

# -*- coding: utf-8 -*-
import os
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/familles.py"
s = open(F, encoding="utf-8").read()
a = s.index("# ------------------------------------------------------------------ poussoir sous capot a ressort"); b = s.index("# ------------------------------------------------------------------ petit poussoir metallique")
neuf = '''# ------------------------------------------------------------------ poussoir sous capot a ressort (ANCILL, MICRO, DUMP) [M] : capot 19,7 x 21,5 x 10 a jupe, fenetre 15,8 ; deux oreilles entre 3,6 et 7,6 mm de l'axe, ressort entre elles
def capot(fin="noir_satin", legendes=(), face="face_grise", l=19.8, h=21.6, z=10.0, nom="", tete=1):
    """tete : cote ou se trouve la tete ronde de l'axe (+1 a droite, -1 a gauche) ; l'autre bout est un petit moignon."""
    w, hw, zb, R, o0, o1 = 15.8, 16.0, 2.4, 2.5, 3.6, 7.6; yh, zh = h / 2 + 2.3, z - 2.7; e = z - zb; jeu = .05
    def bague(r, x0, x1, n, a=False, b=False):           # troncon de l'axe entre x0 et x1 ; a, b : bouts fermes
        return suivant_x(tour([(r, 0), (r, x1 - x0)], n, "acier", dessus=b, dessous=a), x0, yh, zh)
    def cote(p):                                         # le modele a la tete a droite ; en miroir pour tete = -1
        if tete > 0: return p
        q = Piece(); q.v = [(-x, y, c) for x, y, c in p.v]; q.f = [tuple(f[::-1]) for f in p.f]; q.uv = [list(u[::-1]) for u in p.uv]; q.m = list(p.m); return q
    def axe(n, haut):
        r0, r1, a0, a1 = 1.0, 1.55, -1.2, 3.3
        if haut:
            pr = []; q = 0.0
            while q < a1 - a0 - .3: pr += [(r1, q), (r1, q + .28), (r1 - .32, q + .42), (r1 - .32, q + .46)]; q += .56
            sp = suivant_x(tour(pr + [(r1, a1 - a0)], n, "acier", dessous=True), a0, yh, zh)
            tt = suivant_x(tour([(2.05, 0)] + arrondi(2.05, 1.15, .9, 1.95, 7) + [(.75, 1.95), (.7, 1.55)], n, "acier", dessous=True), o1 + jeu, yh, zh)
        else: sp = bague(r1, a0, a1, n, True, True); tt = suivant_x(tour([(2.05, 0), (2.05, 1.2), (1.5, 1.85)], n, "acier", dessous=True), o1 + jeu, yh, zh)
        return cote(bague(r0, -o1 - 1.35, -o1 - jeu, n, True, False) + bague(r0, -o0 + jeu, a0, n) + sp + bague(r0, a1, o0 - jeu, n) + tt)
    pr_b = [(0, 0), (0, 1.8), (.4, 2.2), (2.5, 2.2), (2.5, .02)]; hb = [(0, -.2)] + [(.4 - a, b) for a, b in arrondi(.4, 1.8, 0, 2.2, 5)] + [(2.5, 2.2), (2.6, 2.1), (2.6, 1.0)]
    embase = lambda k, q: coussin(l + 1.4, h + 1.0, 1.0, q, k, "noir_satin", dessus=False); pat = lambda k: coussin(6.4, 2.6, .5, [(0, 0), (0, zh - 2.3), (.5, zh - 1.8)], k, "noir_satin", cy=yh + .3)
    ps = coussin(w - .6, hw - .6, 1.0, [(0, 1.2), (0, 4.4), (.4, 4.8)], 2, "touche_carree", dessus=False) + coussin(w - 1.4, hw - 1.4, .8, [(0, 4.8)], 2, face); hps = coussin(w - .6, hw - .6, 1.0, [(0, 1.0)] + [(.4 - a, b) for a, b in arrondi(.4, 4.4, 0, 4.8, 5)], 8, "touche_carree", dessus=False) + coussin(w - 1.4, hw - 1.4, .8, [(0, 4.8), (.1, 4.82)], 6, face)
    fx = embase(2, pr_b) + pat(2) + axe(10, False); hf = embase(8, hb) + pat(4) + axe(48, True)
    def mobile(k, haut):
        c = anneau(l, h, 1.1, k); f = anneau(w, hw, .7, k); p = tole(c, [f], e, .4, 0, fin, z=z, dos=True, haut=haut)
        for sx in (-1, 1):                              # oreilles autour de l'axe
            n = 6 if not haut else 24; a = np.linspace(PI / 2, -PI / 2, n + 1); pr = [(h / 2 - .36, zh + R), *[(yh + R * math.cos(t), zh + R * math.sin(t)) for t in a], (h / 2 - .36, zh - R)]; pr = [(-y_, z_) for y_, z_ in pr]; b = tole(pr, (), o1 - o0, .3, 0, fin, z=(o1 - o0) / 2, dos=True, haut=haut); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, -1, 0), (0, 0, 1), (-1, 0, 0), (sx * (o0 + o1) / 2, 0, 0); p = p + b.T(M)
        return p
    vit = quad(-w / 2 - .3, w / 2 + .3, -hw / 2 - .3, hw / 2 + .3, z - 1.5, "CKP_VERRE", True); L, mv = {}, {"MOBILE": ("translation", (0, 0, 1), (0, 0, 0), {"RELACHE": 0, "APPUYE": -1.4}, True), "CAPOT": ("rotation", (-1, 0, 0), (0, yh, zh), {"FERME": 0, "OUVERT": 100}, True)}
    for c, (x, y, a, b) in dict(legendes).items(): L[c] = P._disque_uv(quad(x - a / 2, x + a / 2, y - b / 2, y + b / 2, 4.86, "CKP_VOYANTS")); mv["LUM_" + c] = mv["MOBILE"]
    return Famille(("capot", nom, fin, tuple(sorted(dict(legendes).items())), face, tete), {"FIXE": fx, "MOBILE": ps, "CAPOT": mobile(2, False) + vit}, {"FIXE": hf, "MOBILE": hps, "CAPOT": mobile(8, True)}, L, mv)


'''
s = s[:a] + neuf + s[b:]
# lampe ambre du levier : la seule surface du dehors, sans les flancs qui touchaient ceux de la bande
x0 = "{\"AMBRE\": bande(24, 3, .16, \"CKP_VOYANTS\")}"; assert x0 in s
s = s.replace(x0, "{\"AMBRE\": lampe(24, 3)}")
y0 = "    def bras(k): return loft("; assert y0 in s
s = s.replace(y0, "    def lampe(n, k): return tour([(R - .35 * (q / 4.0) ** 2 + .16, q) for q in np.linspace(-3.8, 3.8, k)], n, \"CKP_VOYANTS\", dessus=False, a0=0).T(cadre_local((0, yc, zc), (1, 0, 0), (0, 1, 0)))\n" + y0, 1)
open(F + ".neuf", "w", encoding="utf-8").write(s); os.replace(F + ".neuf", F)
G = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/places.py"; t = open(G, encoding="utf-8").read(); q = "\"face_legende\", nom=\"MICRO\")"; assert q in t
t = t.replace(q, "\"face_legende\", nom=\"MICRO\", tete=-1)"); open(G + ".neuf", "w", encoding="utf-8").write(t); os.replace(G + ".neuf", G); print("ok")

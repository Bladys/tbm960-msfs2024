# premiere retouche : sangles pleines, brin descendant, jonction assise et dossier, accoudoir central
import sys, os
M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def change(f, L):
    p = os.path.join(M, f); s = open(p, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n")
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    compile(s, f, "exec"); open(p, "w", encoding="utf-8", newline="").write(s.replace("\n", nl)); print(f, len(L), "retouches")
# ---------------------------------------------------------------- formes
change("relief_sieges.py", [
 # bouts arriere en dome : le coussin se pince aussi en largeur, il ne traverse plus le dossier
 ("bout=(32.0, 28.0)):", "bout=(32.0, 28.0, 0.0)):"),
 ("s.We, s.Wi = f(\"W\"), f(\"Wi\" if \"Wi\" in sections else \"W\");", "s.bout = bout; pince = lambda g: (lambda t: g(t) - (bout[2] if len(bout) > 2 else 0.0) * (1 - s.dome(t))); s.We, s.Wi = pince(f(\"W\")), pince(f(\"Wi\" if \"Wi\" in sections else \"W\"));"),
 ("s.cran = None; s.bout = bout;", "s.cran = None;"),
 ("k = np.sqrt(np.clip(1 - np.clip(1 - t / s.bout[0], 0, 1) ** 2, 0, 1)); N = np.where(a < 2,", "k = s.dome(t); N = np.where(a < 2,"),
 ("    def W(s, t, cote): return", "    def dome(s, t):\n        \"\"\"0 au debut du coussin, 1 apres la longueur du bout : quart de rond.\"\"\"\n        return np.sqrt(np.clip(1 - np.clip(1 - np.asarray(t, float) / s.bout[0], 0, 1) ** 2, 0, 1))\n\n    def W(s, t, cote): return"),
 # l'assise s'arrete devant le dossier au lieu d'entrer dedans
 ("E = [(-24, 367), (20, 367.5),", "E = [(-8, 367.2), (20, 367.5),"), ("E = [(-24, 356), (20, 356.5),", "E = [(-8, 356.2), (20, 356.5),"),
 ("I = conge([(-22, 296), (-22, 254),", "I = conge([(-6, 296), (-6, 254),"), ("I = conge([(-22, 300), (-22, 277),", "I = conge([(-6, 300), (-6, 277),"),
 ("(7.0, 7.0, 24.0 if rang == \"MI\" else 17.0), 1, creux, fro);", "(7.0, 7.0, 24.0 if rang == \"MI\" else 17.0), 1, creux, fro, None, (34.0, 30.0, 13.0));"),
 ("r = [0, 2.0, 7.5, 16, 27, z(24),", "r = [0, 1.4, 5.0, 10.5, 18.5, z(24),"),
 # dossier : bourrelet lombaire plein, dont le bas rentre sous lui-meme
 ("E = [(-4, -52), (-1, -20), (1, 20), (1.5, 62), (-2, 108),", "E = [(-4, -52), (-1, -20), (2, 20), (4, 62), (-1.5, 108),"),
 ("creux, fro, plis_b, (46.0, 14.0));", "creux, fro, plis_b, (72.0, 22.0, 10.0));"),
 # reins : quelques plis souples pres des coins, plus de rangee reguliere
 ("g = np.random.default_rng(31); n = 11; A = g.random((n, 5))", "PLIS = ((-176, 17, .85, .55, 46), (-143, 23, .55, .30, 62), (-104, 19, .35, .18, 34), (118, 21, .40, .22, 40), (152, 18, .75, .42, 58), (181, 15, .60, .60, 38))      # place, largeur, hauteur, penche, longueur (mm)"),
 ("""        for i in range(n):
            x0 = -165 + 330 * (i + .5 + .5 * (A[i, 0] - .5)) / n; l = 6.5 + 5 * A[i, 1]; d = X - x0 - .20 * (t1 - t) * np.sign(x0) * (.4 + A[i, 2]); h = h + (1.0 + 1.1 * A[i, 3]) * (.75 + .95 * cloche(abs(x0), 100, 62)) * (np.exp(-(d / l) ** 2) - .35 * np.exp(-((d - 1.5 * l) / (.6 * l)) ** 2)) * lisse(t1 - t, 2, 12) * lisse(t1 - t, 60 + 30 * A[i, 4], 18)
        return h - .5 * lisse(t1 - t, 2, 12) * lisse(t1 - t, 80, 18)
""", """        for x0, l, am, pen, lo in PLIS: d = X - x0 + pen * (t1 - t) * np.sign(x0); h = h + am * np.exp(-(d / l) ** 2) * lisse(t1 - t, 1, 14) * lisse(t1 - t, lo + 22, .35 * lo)
        return h
"""),
 ("r, o_ = plis_de_couture(g, dd[j], ss[j], co[j], numero[nom], (b1, b2)); hh[j] += r;", "r, o_ = plis_de_couture(g, dd[j], ss[j], co[j], numero[nom], (b1, b2), .25 if n.genre == \"reins\" else 1.0); hh[j] += r;"),
 ("def plis_de_couture(genre, d, s, cote, graine, B):", "def plis_de_couture(genre, d, s, cote, graine, B, douceur=1.0):"),
 ("p, w, amp, pas, portee, d0 = COUTURE[genre]; e =", "p, w, amp, pas, portee, d0 = COUTURE[genre]; amp = amp * douceur; e ="),
 # accoudoir central : il remplit l'intervalle des dossiers et descend jusqu'aux assises
 ("c = Bras([(40, 82), (22, 97), (6, 120), (-5, 158), (-9, 230), (-10, 330), (-10, 398)], lambda t: 33.0 + 1.5 * lisse(t, 0, 60), lambda t: 21.0 + 9.0 * lisse(t, 5, 90), -10.1 * IN, (10.0, 5.0))",
  "c = Bras([(70, 34), (50, 47), (28, 72), (10, 108), (-3, 156), (-9, 230), (-10, 330), (-10, 398)], lambda t: 37.0 + 4.0 * lisse(t, 0, 70), lambda t: 17.0 + 13.0 * lisse(t, 5, 120), -10.1 * IN, (12.0, 5.0))"),
])
# ---------------------------------------------------------------- sangles
change("pieces_fus_sieges.py", [
 ('SANGLE = "sangle_claire"                                  # SOFT MOON ; "sangle_sombre" pour l\'interieur noir', 'SANGLE = "sangle_sombre"                                  # noire, comme sur les photos 11 et 20 du vrai 960 ; "sangle_claire" : SOFT MOON\nEP_SANGLE = 2.0                                           # epaisseur d\'une sangle, en mm'),
 ("def ventrale(c, dy):", '''def sangle(G, N, e=EP_SANGLE, u0=0.0, bouts=(False, False)):
    """Sangle pleine : dessus G (m, 5, 3) en mm, N (m, 3) vers celui qui regarde, epaisseur e ; chants arrondis, dessous, et bouts coupes si demande. Le sens des faces est mesure, jamais suppose."""
    G = np.asarray(G, float); N = u(np.asarray(N, float)); m = len(G); e = np.broadcast_to(np.asarray(e, float), m)[:, None]; E = u(G[:, 4] - G[:, 0]); a, b = G[:, 0], G[:, 4]; r = np.minimum(.6, .3 * e); L = [a + E * r, G[:, 1], G[:, 2], G[:, 3], b - E * r, b - N * r, b - N * (e - r), b - E * r - N * e, a + E * r - N * e, a - N * (e - r), a - N * r]
    Q = np.stack(L, 1); x = np.array([-23.4, -12, 0, 12, 23.4, 23.8, 23.8, 23.4, -23.4, -23.8, -23.8]); B = RB.B[SANGLE]; v = B["v0"] + (B["v1"] - B["v0"]) * (.5 + x / 48.0); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 2], axis=0), axis=1))] / B["tuile_mm"] + u0; F, UV = [], []
    for i in range(m - 1):
        for j in range(11): k = (j + 1) % 11; F.append((i * 11 + j, (i + 1) * 11 + j, (i + 1) * 11 + k, i * 11 + k)); UV.append([(s[i], v[j]), (s[i + 1], v[j]), (s[i + 1], v[k]), (s[i], v[k])])
    V = Q.reshape(-1, 3); q = np.array([F[i * 11 + j] for i in range(m - 1) for j in (1, 2)]); n = np.cross(V[q[:, 1]] - V[q[:, 0]], V[q[:, 3]] - V[q[:, 0]]); sg = float((n * np.repeat((N[:-1] + N[1:]) / 2, 2, 0)).sum())
    for i, o in ((0, 1), (m - 1, -1)):
        if bouts[0 if i == 0 else 1]: f = [i * 11 + j for j in range(11)][::o]; F.append(tuple(f)); UV.append([(s[i], v[k % 11]) for k in f])
    if sg < 0: F = [f[::-1] for f in F]; UV = [w[::-1] for w in UV]
    p = Piece().ajoute(V * MM, F, UV, "bande"); p.sens = True; return p


def ventrale(c, dy):'''),
 ("f = f + 1.3 + 1.4 * lisse(xs, 116, 146);", "f = f + EP_SANGLE + .3 + (EP_SANGLE + .5) * lisse(xs, 116, 146);"),
 ("f[j] = np.maximum(h, a[j] + 1.3);", "f[j] = np.maximum(h, a[j] + EP_SANGLE + .3);"),
 ("N = N * np.sign(N[:, 1:2]); e = 1.2 + 1.6 * lisse(xs, -28, -36)\n", "N = N * np.sign(N[:, 1:2]); e = EP_SANGLE + 1.0 * lisse(xs, -28, -36)      # doublee par la couture pres de la languette\n"),
 ("e = np.r_[e, .6]; p = bande_g(tranche(G, N, e)[:, ::-1], SANGLE)", "e = np.r_[e, .8]; p = sangle(G, N, e)"),
 ("ZA = -24 + (z1[None] + 24) * r[:, None];", "ZA = -7 + (z1[None] + 7) * r[:, None];"),
 ("YA = YA.max(1, keepdims=True) * .5 + YA * .5 + 1.0; A = np.stack([XA, YA, ZA], -1); q = bande_g(tranche(A, np.broadcast_to(np.array([0, 1.0, 0]), (6, 3)), 1.2)[:, ::-1], SANGLE)", "YA = YA.max(1, keepdims=True) * .5 + YA * .5 + EP_SANGLE + .1; A = np.stack([XA, YA, ZA], -1); q = sangle(A, np.broadcast_to(np.array([0, 1.0, 0]), (6, 3)))"),
 ("pli = np.stack([G[0], A[-1][::-1]], 0); return p + q + bande_g(pli if np.cross(pli[1, 0] - pli[0, 0], pli[0, 1] - pli[0, 0])[1] > 0 else pli[:, ::-1], SANGLE), S0", """a, b = A[-1][::-1], G[0]; w = u(np.array([1.0, 0, 1.0])); g = np.linspace(0, math.pi, 6)[:, None, None]; r_ = (b - a) / 2; pl = (a + b) / 2 - np.cos(g) * r_ + np.sin(g) * np.linalg.norm(r_, axis=1)[None, :, None] * w; nr = -np.cos(g[:, 0]) * np.array([0, 1.0, 0]) + np.sin(g[:, 0]) * w      # pli a 45 degres : demi-tour arrondi
    pl = bande_sens(pl, nr); return p + q + pl, S0"""),
 ("def boucle(S0):", '''def bande_sens(G, N):
    """Nappe de sangle sans epaisseur (pli), tournee vers N (m, 3)."""
    n = np.cross(G[1, 2] - G[0, 2], G[0, 3] - G[0, 2]); k = np.cross(G[-1, 2] - G[-2, 2], G[-2, 3] - G[-2, 2]); return bande_g(G if n @ N[0] + k @ N[-1] > 0 else G[:, ::-1], SANGLE)


def boucle(S0):'''),
])

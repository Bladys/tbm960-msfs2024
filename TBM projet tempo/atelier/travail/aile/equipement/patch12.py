import os
FD = os.environ["FDW"]
f = FD + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
a = s.index("def plaquette():"); b = s.index("def plaque_terre():")
s = s[:a] + '''def pan_plaquette(k):
    """moitié arrière (k = -1) ou avant (k = 1) de la plaquette : pan plan tendu entre quatre points de la peau. Rend la fonction (X vers l'avant, Y) -> point"""
    x, a, l, h = PLAQ; q = PEAU.point(Decale(x, a, "h")([(0, -l / 2), (0, l / 2), (k * h / 2, -l / 2), (k * h / 2, l / 2)]), .009)
    def point(P): P = np.asarray(P, float).reshape(-1, 2); u, v = (P[:, :1] / (k * h / 2)), P[:, 1:] / l + .5; return (1 - u) * ((1 - v) * q[0] + v * q[1]) + u * ((1 - v) * q[2] + v * q[3])
    return point


def plaquette():
    x, a, l, h = PLAQ; r, p, N = .12, Piece(), PEAU.normale(uv(x, a, "h"))[0]
    for k in (-1, 1):
        t = np.radians([0, 45, 90]); C = [(0, -l / 2)] + [(k * (h / 2 - r + r * math.sin(b)), -l / 2 + r - r * math.cos(b)) for b in t] + [(k * (h / 2 - r + r * math.cos(b)), l / 2 - r + r * math.sin(b)) for b in t] + [(0, l / 2)]; V = pan_plaquette(k)(C); n = len(C); W = V - .045 * N; F_ = [tuple(range(n))] + [(i + 1, i, n + i, n + i + 1) for i in range(n - 1)]; U = [[(c_[1], c_[0]) for c_ in C]] + [[(8 + i + 1, k * 3), (8 + i, k * 3), (8 + i, k * 3 + .045), (8 + i + 1, k * 3 + .045)] for i in range(n - 1)]
        if np.cross(V[3] - V[0], V[-1] - V[0]) @ N < 0: F_ = [f_[::-1] for f_ in F_]; U = [u[::-1] for u in U]
        p.ajoute(np.vstack([V, W]), F_, U, "autocollant_blanc")
    return [dict(p=garde_sens(lisse(p, 20)), nom="EQ_PLACARD", ouvert=1, libelle="Plaquette du carburant, autocollante", ref="[O] manuel, dessin 8", eclate=(0, 4, 0), atlas="Y", densite=.6)]


''' + s[b:]
a = s.index("    for k, da in ((1, -1), (2, 1)):      # texte de la plaquette"); b = s.index('    o, n = _sur(bx, ba, "h"); o = tuple(np.array(o) + .12')
s = s[:a] + '''    for k, da in ((1, -1), (2, 1)):      # texte de la plaquette, à .05 in du bord : une bande de 1,01 in par pan (« _1 » vers l'arrière)
        q = pan_plaquette(da)([(da * .495, 0), (da * .495, -1), (da * .495, 1), (0, 0), (da, 0)]); t = q[2] - q[1]; t = norme(t * np.sign(t[0])); n = norme(np.cross(q[4] - q[3], t)); n = n * np.sign(n[1])
        L.append(dict(nom="eq_placard_carburant_%d" % k, sur="EQ_PLACARD", o=tuple(map(float, q[0])), n=tuple(map(float, n)), x=tuple(map(float, t)), l=PLAQ[2] - .10, h=1.01, libelle="Plaquette du carburant : type, capacité, additif, bande %d" % k, ref="[O] manuel, redessinée"))
''' + s[b:]
open(f, "w", encoding="utf8").write(s)

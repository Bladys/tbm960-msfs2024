import os
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_equipement.py"; s = open(F, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
r('''def au_ras(X, a):
    """x (H) du point''', '''def _courbe(E, tol=.008, lmax=1.3):
    """mêmes points mesurés, reliés par une courbe (cubique le long du contour) au lieu de segments ; les trois points de chaque bout, cachés dans le bord d'attaque, ne bougent pas"""
    M = E[3:-3]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(M, axis=0), axis=1))]; t = np.linspace(0, s[-1], 900); P = np.stack([pchip(s, M[:, 0])(t), 0 * t, pchip(s, M[:, 1])(t)], 1); return np.concatenate([E[:3], P[stations(P, tol, lmax)][:, [0, 2]], E[-3:]])


EMPREINTE = _courbe(EMPREINTE)


def au_ras(X, a):
    """x (H) du point''')
r('''lis = T.moulure(PEAU, uv(X[:, 0], X[:, 1], "h"), [(-.02, -.02), (.070, -.02), (.060, .010), (-.02, .070)], "mastic_noir", ferme=False)''', '''lis = lisere(uv(X[:, 0], X[:, 1], "h"))''')
r('''def sur_corps(y, a, cote):''', '''def lisere(P):
    """filet de mastic de 2 mm au bord de la langue : pied sur la peau, arête, puis retour sous la surface du capot ; aminci aux deux bouts. Bande ouverte : son envers est dans le capot"""
    t = np.gradient(P, axis=0); N = np.stack([t[:, 1], -t[:, 0]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign(((P - uv(X0, -139.5, "h").reshape(2)) * N).sum(1).mean()); L = T.longueur(P, False); k = np.minimum(1, .35 + 1.3 * np.minimum(L, L[-1] - L)); o = np.ones(len(P)); m = len(P); FA, U = [], []
    V = np.concatenate([PEAU.point(P + (.070 * k)[:, None] * N, -.008 * o), PEAU.point(P + (.040 * k)[:, None] * N, .046 * k), PEAU.point(P - .035 * N, .026 * k)])
    for r in range(2):
        for j in range(m - 1): FA.append((r * m + j, r * m + j + 1, (r + 1) * m + j + 1, (r + 1) * m + j)); U.append([(L[j], .06 * r), (L[j + 1], .06 * r), (L[j + 1], .06 * r + .06), (L[j], .06 * r + .06)])
    q = [V[b] for b in FA[m + m // 2][:3]]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ PEAU.normale(P[m // 2][None])[0] < 0: FA = [f[::-1] for f in FA]; U = [u[::-1] for u in U]
    p = Piece(); p.ajoute(V, FA, U, "mastic_noir"); return garde_sens(lisse(p, 80))


def sur_corps(y, a, cote):''')
r('''eclate=(0, 5, 0), atlas="X", densite=.7, **k),''', '''eclate=(0, 5, 0), atlas="X", densite=.7, ouvert=1, **k),''')
r('"EQ_RADAR_COLLIER", triangles=860,', '"EQ_RADAR_COLLIER", triangles=850,')
open(F + ".bord", "w", encoding="utf-8", newline="\n").write(s); os.replace(F + ".bord", F); print("ok equipement")

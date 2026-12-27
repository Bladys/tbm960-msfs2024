import re
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/queue/src/fuselage/pieces_fus_peau.py"
s = open(f, encoding="utf-8", newline="").read(); assert "\r" not in s
i = s.index("def feuillure():"); j = s.index("def feuillure_panneau_droit():"); assert s.count("def feuillure():") == 1
neuf = '''# ------------------------------------------------------------------ bande noire au fond du joint du capot
def _langue(l):
    """profil sous une partie fixe du capot : marche de .225 po derriere le joint, puis langue de l pouces sous sa peau interieure (epaisse de .14 a .21 po) ; le capot se resserre de .065 po par pouce vers le nez."""
    return [(-.036, .115), (-.036, .275), (l, .275 + .065 * l), (l, .225 + .065 * l), (.020, .225), (.020, .060)]


_PORTE = [(-.036, .115), (-.036, .450), (-.006, .450), (-.006, .120), (.045, .115), (.045, .060)]      # devant les deux portes du moteur : levre de .045 po au fond de la fente, et jupe mince devant l'ame verte du cadre ; le bourrelet rouge, .08 po plus en avant, reste visible porte ouverte [V]
_SEUIL = [(-.036, .115), (-.036, .122), (-.006, .122), (-.006, .117), (.070, .115), (.070, .060)]      # sous les portes : le cadre passe juste dessous et ferme deja la fente, la levre le couvre


def profil_feuillure(t):
    """profil de la bande aux angles t (tableau n x 8 x 2 : avance devant le bord de la peau, profondeur) : il change le long du contour, langue sous le dessus fixe et sous le capot inferieur, simple levre devant les portes."""
    a = F.A_JOINT; h = lambda x: float(S.theta_x(x, a, False)); b = lambda y: float(S.theta_y(y, a, 1))
    L = [(0.0, _langue(.60)), (h(2.55), _langue(.60)), (h(2.93), _langue(.15)), (h(2.97), _langue(.03)), (h(3.25), _PORTE), (b(-6.75), _PORTE), (b(-6.95), _SEUIL), (b(-7.97), _SEUIL), (b(-8.02), _langue(.03)), (b(-8.06), _langue(.15)), (b(-8.45), _langue(.60)), (PI, _langue(.60))]
    T_ = [q[0] for q in L]; P = np.array([[(-.9, .055), (-.9, .115)] + q[1] for q in L]); t = np.abs(np.asarray(t, float)); return np.stack([[np.interp(t, T_, P[:, j, c]) for c in (0, 1)] for j in range(P.shape[1])], 0).transpose(2, 0, 1), T_


def feuillure():
    """bande noire au fond du joint du capot : on ne voit ni le ciel ni l'interieur par la fente. Elle s'arrete devant le puits du train. Ses sommets suivent ceux du bord de la peau."""
    tp = float(S.theta_x(F.PUITS_X(F.A_JOINT) + .25, F.A_JOINT, True)); t = np.r_[bord_transversal(F.A_JOINT), profil_feuillure(0.0)[1][1:-1]]; t = np.unique(np.round(np.r_[t[t < tp - .01], tp], 6)); t = t[np.r_[True, np.diff(t) > 1e-4]]; t = np.r_[-t[:0:-1], t]; a = bord_avant(t); q = profil_feuillure(t)[0]; n, m = q.shape[:2]
    P = [S.point(t, a + np.minimum(q[:, j, 0], 0), -q[:, j, 1]) + np.stack([0 * t, 0 * t, np.maximum(q[:, j, 0], 0)], 1) for j in range(m)]      # devant la peau, la bande avance tout droit
    G = np.stack(P, 1); V = G.reshape(-1, 3); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[2], axis=0), axis=1))]; l = np.c_[np.zeros(n), np.cumsum(np.linalg.norm(np.diff(np.concatenate([G, G[:, :1]], 1), axis=1), axis=2), 1)]; Fa, U = [], []
    for i in range(n - 1):
        o = 15 * int(L[i] // 80)
        for j in range(m): r = (j + 1) % m; Fa.append((i * m + j, (i + 1) * m + j, (i + 1) * m + r, i * m + r)); U.append([(L[i], l[i, j] + o), (L[i + 1], l[i + 1, j] + o), (L[i + 1], l[i + 1, j + 1] + o), (L[i], l[i, j + 1] + o)])
    for i, s in ((0, 1), (n - 1, -1)):             # deux bouts, en trois quadrilateres convexes
        for g in ((0, 1, 2, 7), (2, 3, 6, 7), (3, 4, 5, 6)): Fa.append(tuple(i * m + j for j in g)[::s]); U.append([(300 + q[i, j, 0], 40 * (s + 1) + q[i, j, 1]) for j in g][::s])
    p = Piece().ajoute(V, Fa, U, "joint_noir"); v = sum(float(np.dot(p.v[f[0]], np.cross(p.v[f[i]], p.v[f[i + 1]]))) for f in p.f for i in range(1, len(f) - 1)); return p if v > 0 else Piece().ajoute(V, [f[::-1] for f in Fa], [u[::-1] for u in U], "joint_noir")


'''
s = s[:i] + neuf + s[j:]; open(f, "w", encoding="utf-8", newline="").write(s); print("ecrit", len(s))

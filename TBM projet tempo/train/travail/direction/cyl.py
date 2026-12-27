from camgh import *
def sil(x, y, z, r, R=None, t=None, f=None):
    a = np.linspace(0, 2 * math.pi, 361); u = pj([T(x, y + r * math.sin(b), z + r * math.cos(b)) for b in a], R, t, f); i, j = np.argmin(u[:, 1]), np.argmax(u[:, 1]); return np.round(u[i], 1), round(math.degrees(a[i])), np.round(u[j], 1), round(math.degrees(a[j]))
if __name__ == "__main__":
    for n, x, y, z, r in (("grande oreille X -2.2", -2.2, 21.95, 2.55, 1.25), ("oreille X -2.9", -2.9, 21.95, 2.55, 1.25), ("axe chrome X -.55", -.55, 21.95, 2.55, .49), ("bras X 3", 3, 27.3, 1.75, .92), ("barre", 3, 25.55, 3.75, .31)): print(n, *sil(x, y, z, r))
    c = np.array(C["c"]); print("centre image (px photo)", np.round((c - [Q["x0"], Q["y0"]]) * k, 0), " echelle px/in a l'axe chrome :", np.round(np.linalg.norm(pj([T(-.05, 21.95, 2.55)]) - pj([T(-1.05, 21.95, 2.55)])), 1))

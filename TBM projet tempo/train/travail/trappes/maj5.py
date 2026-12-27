# -*- coding: utf-8 -*-
import re, io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
a=s.index("    bord_ = lambda x, y: float(np.min(E2[:, 0]"); b=s.index("    Q = np.array(sommets); ns = len(Q)")
s=s[:a]+'''    marge = lambda x, y: float(np.min(E2[:, 0] * (y - C2[:, 1]) - E2[:, 1] * (x - C2[:, 0]))); pas_u, pas_s = .325, .375; rh = pas_u / 1.5; pts, num, aretes = [], {}, set(); nt = len(tour)

    def point(x, y, d):                                                                                   # sommet du relief, unique ; None trop pres du bord de la rampe
        cle = (round(x, 3), round(y, 3)); e = marge(x, y)
        if e <= .045: return None
        if cle not in num: num[cle] = nt + len(pts); pts.append((x, y, d * min(1.0, (e - .02) / .10)))
        return num[cle]
    for j in range(16):
        for m in range(-1, 5):                                                                            # une cuvette : le fond, un anneau a mi-hauteur, six coins relies par les cloisons
            sc, uc = .10 + (m + .5 * (j % 2)) * pas_s, C2[:, 1].min() + .12 + j * pas_u; d_ = CREUX * (1 - .34 * ((7 * m + 5 * j + 3 * (c > 0)) % 5) / 4); dirs = [(math.cos(t), math.sin(t)) for t in np.radians(range(30, 390, 60))]
            point(sc, uc, d_); [point(sc + .52 * rh * p, uc + .52 * rh * q, .5 * d_) for p, q in dirs]; coins = [point(sc + rh * p, uc + rh * q, 0.0) for p, q in dirs]
            aretes |= {tuple(sorted((p, q))) for p, q in zip(coins, coins[1:] + coins[:1]) if p is not None and q is not None}
    base = len(sommets); sommets += [np.array([y, a2 - x * pente[1], v2 + x * pente[0]]) - q * np.array([0, pente[0], pente[1]]) for x, y, q in pts]; no_ = tour + list(range(base, base + len(pts)))
    r_ = delaunay_2d_cdt([tuple(map(float, q)) for q in C2] + [(float(x), float(y)) for x, y, _ in pts], sorted(aretes), [list(range(nt))], 1, 1e-6); NID = [tuple(no_[r_[3][j][0]] for j in f)[::-1] for f in r_[2]]
'''+s[b:]
ech('A(hexa(.165, .19).T(rot("X", 180)),','A(hexa(.165, .19, 0, "cadmium_jaune").T(rot("X", 180)),')
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ok",len(s))

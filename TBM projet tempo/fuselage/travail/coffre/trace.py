# trace des lignes connues (repere H) sur une vue calee : trace.py vue x0 y0 x1 y1 k sortie
import sys, json
from camera import *
from PIL import Image, ImageDraw, ImageFont
W_ = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"
PH = json.load(open(W_ + "src/photos_fus.json", encoding="utf8"))


def projette(v, P):
    q = PH["vues"][v]; c = PH["cameras"][q["photo"]]; X = (np.asarray(P, float).reshape(-1, 3) - c["pos"]) @ np.array(c["R"]).T; k = 1200 / q["w"]; return np.stack([(c["w"] / 2 + c["f"] * X[:, 0] / X[:, 2] - q["x0"]) * k, (c["h"] / 2 + c["f"] * X[:, 1] / X[:, 2] - q["y0"]) * k], 1)


def rayon(v, uv):
    q = PH["vues"][v]; c = PH["cameras"][q["photo"]]; uv = np.asarray(uv, float).reshape(-1, 2) * q["w"] / 1200 + [q["x0"], q["y0"]]; d = np.stack([(uv[:, 0] - c["w"] / 2) / c["f"], (uv[:, 1] - c["h"] / 2) / c["f"], np.ones(len(uv))], 1) @ np.array(c["R"]); return np.array(c["pos"]), d / np.linalg.norm(d, axis=1, keepdims=True)


def sur_peau(v, uv, cote=1):
    """points de la peau (surface S, ou capot si a > -73.15) vus aux pixels uv : dichotomie sur la distance"""
    p, d = rayon(v, uv); lo = np.full(len(d), 0.0); t = np.array([(cote * 27 - p[0]) / x[0] for x in d])
    # marche vers l'interieur : cherche le premier passage sous la peau
    for i in range(len(d)):
        s = np.linspace(t[i], t[i] + 30 / abs(d[i][0]), 1500); Q = p + s[:, None] * d[i]; a = Q[:, 2]
        A = _c["s"]; dedans = np.zeros(len(s), bool); m = a > -73.15
        if (~m).any():
            th = np.arctan2(Q[~m, 0], Q[~m, 1] - S.YC(Q[~m, 2])); R = S.point(th, Q[~m, 2]); dedans[~m] = np.hypot(Q[~m, 0], Q[~m, 1] - S.YC(Q[~m, 2])) <= np.hypot(R[:, 0], R[:, 1] - S.YC(Q[~m, 2]))
        for j in np.nonzero(m)[0]:
            k = int(np.clip(round((-3.85 - a[j] - A[0]) / .25), 0, len(A) - 1)); D = _c["D"][k]; kk = np.maximum.accumulate(-D[:, 1]); dedans[j] = cote * Q[j, 0] <= np.interp(-Q[j, 1], kk, D[:, 0])
        j = np.argmax(dedans); lo[i] = s[j]
    return p + lo[:, None] * d


if __name__ == "__main__":
    from camera import _c
    v, x0, y0, x1, y1, k, out = sys.argv[1], *map(float, sys.argv[2:7]), sys.argv[7]
    im = Image.open(W_ + "vues_fus/" + v + ".jpg").convert("RGB").crop((int(x0), int(y0), int(x1), int(y1))); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); d = ImageDraw.Draw(im)
    def ligne(P, coul, l=1): d.line([tuple((q - [int(x0), int(y0)]) * k) for q in projette(v, P)], fill=coul, width=l)
    y = np.linspace(-23, 14, 60); ligne([capot(69.3, t) for t in y if t < -5], (255, 0, 0)); ligne(S.flanc(y, np.full(60, -73.15), 1), (255, 0, 0))
    for a, c in ((-74.15, (255, 160, 0)), (-75.15, (255, 255, 0))): ligne(S.flanc(y, np.full(60, a), 1), c)
    K, C = F.trou("soute"); P = K.point(T.serre(C, .5, .5)); ligne(np.r_[P, P[:1]], (0, 255, 0))
    im.save(out, quality=90); print(out, im.size)
from camera import _c

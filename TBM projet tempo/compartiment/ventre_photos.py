"""Ligne basse du capot avant : silhouette du modele projetee dans chaque photo calee, comparee au bord lu colonne par colonne. Ecart > 0 : le vrai ventre est plus haut que le mien."""
from droit_tube import *
from PIL import Image, ImageDraw
import json
C_ = json.load(open(os.path.join(ICI, "../fuselage/src/photos_fus.json")))["cameras"]
def sil(ph):
    P = []
    for s in np.arange(5.0, 72.0, .5):
        d = PC.demi(float(s)); d = d[d[:, 1] < -10]
        for c in (1, -1): P.append(np.c_[d * [c, 1], np.full(len(d), A_S - s)])
    P = np.vstack(P); p = proj(ph, P); return P, p
def strip(ph, haut=70, bas=30, z=3, s0=6, s1=46):
    P, p = sil(ph); im = Image.open(os.path.join(ICI, "../fuselage/pointage/photos/%s.jpg" % ph)).convert("RGB"); G = np.asarray(im.convert("L"), float); s = A_S - P[:, 2]; m = (s > s0) & (s < s1); x0, x1 = int(p[m, 0].min()), int(p[m, 0].max()); out = []
    for u in range(x0 + 2, x1 - 2):
        k = np.abs(p[:, 0] - u) < 3.0
        if not k.any(): out.append((u, np.nan, np.nan)); continue
        i = np.flatnonzero(k)[p[k, 1].argmax()]; out.append((u, p[i, 1], s[i]))
    T_ = np.array(out); return im, G, T_
if __name__ == "__main__":
    for ph in sys.argv[1].split(","):
        im, G, T_ = strip(ph); y0, y1 = int(np.nanmin(T_[:, 1])) - 60, int(np.nanmax(T_[:, 1])) + 25; x0, x1 = int(T_[0, 0]), int(T_[-1, 0]); z = max(1, round(1500 / (x1 - x0), 2)); q = im.crop((x0, y0, x1, y1)); q = q.resize((int(q.width * z), int(q.height * z)), Image.LANCZOS).point(lambda v: min(255, int(255 * (v / 255) ** .55))); d = ImageDraw.Draw(q)
        d.line([((u - x0) * z, (v - y0) * z) for u, v, _ in T_ if v == v], fill="#00ff40"); ech = None
        for s in range(6, 46, 2):
            i = np.nanargmin(np.abs(T_[:, 2] - s)); d.line(((T_[i, 0] - x0) * z, 0, (T_[i, 0] - x0) * z, 10), fill="#ffff00"); d.text(((T_[i, 0] - x0) * z + 2, 2), "%d" % s, fill="#ffff00")
        a, b = proj(ph, np.array([[0, -23, A_S - 25.0], [0, -24, A_S - 25.0]])); e = np.linalg.norm(a - b); 
        for k in range(1, 4): d.line([((u - x0) * z, (v - k * e - y0) * z) for u, v, _ in T_ if v == v], fill="#ff30ff" if k == 1 else "#806080")
        q.save("r3/ext/ventre_%s.jpg" % ph, quality=93); print(ph, q.size, "px/po %.1f" % e)

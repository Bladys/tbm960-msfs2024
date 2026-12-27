# écarts de silhouette du dernier tour : ligne haute, photo contre rendu, dans le même quadrant des images mêlées
import sys, numpy as np
from PIL import Image
def haut(im, x, y0, y1, s=1):
    c = im[y0:y1, x - 1:x + 2].mean(1); g = np.convolve(c, [1, 1, 1, 0, -1, -1, -1], "valid") * s; return y0 + 3 + int(g.argmax())
for n, cols, (y0, y1), ppi in (("hegm", range(180, 860, 20), (60, 145), 106.6), ("eb554", range(330, 1120, 30), (215, 330), 12.1 * 4 * 0.75)):
    m = Image.open("vues/mele_%s_t6.jpg" % n).convert("L"); W, H = m.width // 2, m.height // 2; A = np.asarray(m, float); P, R = A[:H, :W], A[:H, W:]; print(n, "quadrant", W, H); D = []
    for x in cols:
        a = haut(P, x, y0, y1); b = haut(R, x, y0, y1, 1); D.append((x, a, b, b - a))
    D = np.array(D); print([tuple(int(v) for v in d) for d in D]); e = D[:, 3]; print(n, "écart médian %.1f px, moyen %.1f, plus grand %.0f px ; en pouces : médian %.3f, 90 %% sous %.3f" % (np.median(e), np.abs(e).mean(), np.abs(e).max(), np.median(e) / ppi, np.percentile(np.abs(e), 90) / ppi))

"""bande noire de l'oblique sur t980 : bords gauche (verre) et droit (levre claire), et leur ecart w a la glace pour plusieurs profondeurs"""
from pts25 import *
from PIL import Image
import sys
suf = sys.argv[1] if len(sys.argv) > 1 else None; R_ = W + "/fuselage/"; im0 = Image.open(R_ + "recherche/portes/t980_pilote_z.jpg").convert("L")
im = im0 if suf in (None, "photo") else Image.open(R_ + "travail/porte_pilote/vues/v980%s.png" % suf).convert("L").resize(im0.size, 3)
I = np.asarray(im, float)
def bil(x, y): x0 = np.floor(x).astype(int); y0 = int(y); f = x - x0; return I[y0, x0] * (1 - f) + I[y0, x0 + 1] * f
def wd(px, D):
    o, r = ray2("980", px); t = np.arange(30, 130, .02); P = o + t[:, None] * r; R = REL(P); L = []; s = -1
    for d in D:
        k = np.abs(R[2] - d); k[np.abs(R[4]) > 4] = 9; i = k.argmin(); L.append(float(R[4, i]) if k[i] < .05 else np.nan); s = float(Q.LV0[((R[:2, i][None] - Q.CV0) ** 2).sum(1).argmin()])
    return s, L
for y in range(168, 500, 14):
    xe = 316 + (y - 163) * (497 - 316) / (507 - 163); x = np.arange(xe - 16, xe + 22, .25); b = bil(x, y); i = b.argmin(); mi = b[i]; r = b[i:min(i + 40, len(b))].max(); l = b[max(i - 40, 0):i + 1].max(); jr = i + np.argmax(b[i:] > (mi + r) / 2); jl = i - np.argmax(b[:i + 1][::-1] > (mi + l) / 2)
    s, wr = wd((x[jr], y), (-.40, -.65, -.9, -1.12, -1.38)); _, wl = wd((x[jl], y), (-.10, -.25, -.40, -.65)); print("y %3d  noir x %.1f..%.1f (min %.0f, g %.0f, d %.0f)  s_v %.1f  droite w a -.40 -.65 -.90 -1.12 -1.38: %s | gauche w a -.10 -.25 -.40 -.65: %s" % (y, x[jl], x[jr], mi, l, r, s, " ".join("%5.2f" % v for v in wr), " ".join("%5.2f" % v for v in wl)))

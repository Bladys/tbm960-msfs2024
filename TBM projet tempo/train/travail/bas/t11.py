from face import *
import os; os.chdir(m.TR + "/travail/bas")
R, V, B, J, C = "#ff0000", "#00d000", "#0060ff", "#ffc000", "#00d0ff"
B0, G, H = (np.array(p) for p in (K.COMPAS_BAS_T, K.COMPAS_GENOU_T, K.COMPAS_HAUT_T))
sb = (G - B0) / np.linalg.norm(G - B0); nb = np.array([0, -sb[2], sb[1]]); sh = (G - H) / np.linalg.norm(G - H); nh = np.array([0, -sh[2], sh[1]]) * -1
def L(O, s, n, x, sw): return np.array([O + np.array([x, 0, 0]) + a * s + b * n for a, b in sw])
def cir(O, s, n, x, r, N=60): return L(O, s, n, x, [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, N)])
for v, x in (("lksn93", -1.9), ("ydy4d3", 1.9)):
    c = m.proj(v, [B0 + [x, 0, 0]], "COMPAS_BAS")[0]; u = m.proj(v, [H + [x, 0, 0]], "COMPAS_HAUT")[0]; print(v, "pivot bas", c, "haut", u, m.VUES[v])
    e = 90 if v == "ydy4d3" else 80
    T = [(cir(B0, sb, nb, x, r), "COMPAS_BAS", k) for r, k in ((.35, C), (.5, V), (.73, R))] + [(L(B0, sb, nb, x, [(-.8, 0), (2, 0)]), "COMPAS_BAS", J), (L(B0, sb, nb, x, [(0, -.8), (0, .8)]), "COMPAS_BAS", J)]
    trace(v, (c[0] - e, c[1] - e, c[0] + e, c[1] + e), 5, T, "t11_%s_bas.jpg" % v)
    T = [(cir(H, sh, nh, x, r), "COMPAS_HAUT", k) for r, k in ((.35, C), (.5, V), (.73, R))] + [(L(H, sh, nh, x, [(-.8, 0), (2, 0)]), "COMPAS_HAUT", J), (L(H, sh, nh, x, [(0, -.8), (0, 1.3)]), "COMPAS_HAUT", J)]
    trace(v, (u[0] - e, u[1] - e, u[0] + e, u[1] + e), 5, T, "t11_%s_haut.jpg" % v)
from PIL import Image
I = [Image.open("t11_%s_%s.jpg" % (v, p)) for v in ("lksn93", "ydy4d3") for p in ("haut", "bas")]; w, h = 940, 940; o = Image.new("RGB", (2 * w, 2 * h), "white")
for k, i in enumerate(I): i.thumbnail((w, h)); o.paste(i, ((k % 2) * w, (k // 2) * h))
o.save("t11.jpg", quality=90); print(o.size)

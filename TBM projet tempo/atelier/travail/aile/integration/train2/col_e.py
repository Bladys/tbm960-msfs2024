import ch, numpy as np, phe, cotes_aile as G
from PIL import Image, ImageDraw
np.set_printoptions(precision=1, suppress=True)
B = G.de_ferme("porte_basse"); J = G.de_ferme("porte_jambe"); BASE = np.array([G.X_JAMBE, G.Y_BAS_FUT, G.A_JAMBE]); up = np.array([0, G.COURSE_AMORTI * phe.AM, 0])
def R(M, xa, prof=0): xa = np.asarray(xa, float); u = np.asarray(G.uv(xa[:, 0], xa[:, 1], "b"), float); P = G.PEAU.point(u) - prof * G.PEAU.normale(u); return P @ M[:3, :3].T + M[:3, 3]
C = np.array(G.PORTE_BASSE); col = R(B, C) + up; pc, _ = phe.pix(col - BASE); pj, _ = phe.pix(R(J, np.array(G.PORTE_JAMBE)) - BASE)
b, h = G.PORTE_JAMBE[-1], G.PORTE_JAMBE[0]; bas = lambda a: b[0] + (a - b[1]) * (h[0] - b[0]) / (h[1] - b[1]); a = np.linspace(-151.8, -157.9, 12)
r0, _ = phe.pix(R(B, np.c_[bas(a) - .073, a], .09) + up - BASE); r1, _ = phe.pix(R(B, np.c_[bas(a) + .127, a], .09) + up - BASE)
P = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/photos/daher_trappe_basse_e.jpg"; im = Image.open(P).convert("RGB"); x0, y0, x1, y1 = 335, 545, 400, 640; k = 14
z = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS); w = z.copy(); d = ImageDraw.Draw(w); f = lambda p: [tuple((q - np.array([x0, y0])) * k) for q in p]
d.line(f(np.vstack([pc, pc[:1]])), fill=(0, 255, 255)); d.line(f(np.vstack([pj, pj[:1]])), fill=(255, 190, 0)); d.line(f(r0), fill=(255, 0, 0)); d.line(f(r1), fill=(255, 0, 0))
o = Image.new("RGB", (2 * z.size[0] + 6, z.size[1]), "red"); o.paste(z, (0, 0)); o.paste(w, (z.size[0] + 6, 0)); o.save("ref/z_e_col.png"); print(o.size, r0[[0, -1]], r1[[0, -1]], pc.min(0), pc.max(0))

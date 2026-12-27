import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
from scene import *
from scipy.optimize import least_squares
PO = 1 / .0254
C = [((20.1, 14.83, -112.9), (118.5, 511.5)), ((20.64, 10.26, -113.1), (92.3, 742.7)), ((14.28, 18.84, -114.4), (414, 317)), ((13.08, 18.84, -114.4), (480, 317))] + [((17.52 - .855 * k, 9.83, -113.6), (335.7 + 44.6 * k, 776.7 + 1.15 * k)) for k in range(6)]
X = np.array([c[0] for c in C]); U = np.array([c[1] for c in C], float)
def base(p):
    cy, cp, cr = p[3:6]; a = np.array([np.sin(cy) * np.cos(cp), np.sin(cp), np.cos(cy) * np.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); return a, r * np.cos(cr) + h * np.sin(cr), h * np.cos(cr) - r * np.sin(cr)
def proj(p, X): a, r, h = base(p); d = X - p[:3]; z = d @ a; return np.c_[p[7] + p[6] * (d @ r) / z, p[8] - p[6] * (d @ h) / z]
def res(p): return np.r_[(proj(p, X) - U).ravel(), (p[:3] - [12.6, 22.3, -142.5]) / 4 * 2, p[5] * 200]
s = min((least_squares(res, [12.6, 22.3, -142.5, 0., -.2, 0, f, cx, cy], x_scale=[3, 3, 3, .1, .1, .05, 500, 200, 200], max_nfev=2000) for f in (900, 1500, 2300) for cx in (300, 700) for cy in (300, 500)), key=lambda s: s.cost); p = s.x
print("cout %.1f oeil %s cap %.1f tangage %.1f roulis %.1f focale %.0f centre %s" % (s.cost, p[:3].round(1), np.degrees(p[3]), np.degrees(p[4]), np.degrees(p[5]), p[6], p[7:].round(0))); print((proj(p, X) - U).round(1).tolist())
np.save(ICI + "cam2.npy", p)
V2 = T + "cockpit_d/integration/travail/modele_v2b"; ok = os.path.exists(V2 + "/TBM960_COCKPIT_LOD0.bin")
for nom, dos in (("n2_copie3", None),) + ((("n2_copie2", V2),) if ok else ()):
    S = [s for s in charge(["FUSELAGE", "HELICE", "COCKPIT"], FERME) if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]
    q = p.copy(); q[:3] /= PO; a, r, h = base(q); f = 1.5; W, H = 619, 786; W2 = max(q[7], W - q[7]); H2 = max(q[8], H - q[8]); LL, HH = int(2 * W2 * f), int(2 * H2 * f); im, Q, Z = rend(S, camera(q[:3], a, r, H2 / q[6]), LL, HH, None, soleil=(-.3, .8, .4)); x0, y0 = int((W2 - q[7]) * f), int((H2 - q[8]) * f); im = im.crop((x0, y0, x0 + int(W * f), y0 + int(H * f))); a_ = Image.open(ICI + "user_2.png").resize(im.size, Image.LANCZOS); o = Image.new("RGB", (im.size[0] * 2, im.size[1])); o.paste(a_, (0, 0)); o.paste(im, (im.size[0], 0)); o.save(ICI + nom + ".png")
print("copie 2 disponible :", ok)

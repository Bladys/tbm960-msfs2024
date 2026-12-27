# -*- coding: utf-8 -*-
"""N850BN recalé sans hypothèse de symétrie : trois vis de l'anneau, joint, silhouette du radome, bord bas et vis basses du boudin (pas 3,555 in). Donne l'empreinte du corps sur l'intrados et la fente."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from calage6 import *
    from calage3 import distl, PH
OR2 = np.array([178.0, -4.24, -129.35]); D = PH["n850"]; W, H = 1800, 1200
def ptn(phi, z, r): f = math.radians(phi); return OR2 + UR * z + r * (EX * math.sin(f) + EY * math.cos(f))
SU = OR2 + (SURF - OR)
def silh2(cam, U):
    q = proj(cam, SU); ce = proj(cam, (OR2 + UR * 7)[None])[0]; w = q - ce; an = np.arctan2(w[:, 1], w[:, 0]); ra = np.linalg.norm(w, axis=1); r = []
    for z in np.asarray(U, float): d = z - ce; m = np.abs((an - math.atan2(d[1], d[0]) + np.pi) % (2 * np.pi) - np.pi) < .05; r.append(np.linalg.norm(d) - (ra[m].max() if m.any() else 0))
    return np.array(r)
AN = np.array([(855, 412), (820, 597), (695, 745)], float); PA = np.array([ptn(90, 0, 6.02), ptn(135, 0, 6.02), ptn(180, 0, 6.02)])
VE = np.array([(1060, 445), (1170, 385), (1282, 320), (1393, 254), (1510, 187), (1625, 124), (1741, 60)], float); VI = np.array([(40, 1012), (160, 950), (277, 884), (394, 816)], float)
c0 = json.load(open(ICI + "/cams.json"))["n850"]; R0 = np.array(c0["R"]); f0 = c0["f"]
XE = np.linspace(184.5, 216, 16); XI = np.linspace(140, 171.2, 16)
def ligne(X, da, dy): return G.peau(X, G.BOUDIN_B(X), "b", .05) + np.array([0, dy, da])
def err(p, tout=False):
    cam = dict(R=rv(p[:3]) @ R0, pos=p[3:6], f=f0 * math.exp(p[6]), cx=W / 2, cy=H / 2); da, dy = p[7], p[8]; xe = p[9] + 3.555 * np.arange(7); xi = p[10] + 3.555 * np.arange(4)
    pe = G.peau(xe, G.BOUDIN_B(xe) - .33, "b", .02) + np.array([0, dy, da]); pi_ = G.peau(xi, G.BOUDIN_B(xi) - .33, "b", .02) + np.array([0, dy, da])
    C = proj(cam, np.array([ptn(f, -.5, 5.95) for f in range(0, 361, 5)])); e = [(proj(cam, PA) - AN).ravel(), .7 * distl(D["joint"], C), .7 * silh2(cam, D["radome"]), .7 * (proj(cam, pe) - VE).ravel(), .7 * (proj(cam, pi_) - VI).ravel(), .5 * distl(D["lignes"][0][2], proj(cam, ligne(XE, da, dy))), .5 * distl(D["lignes"][1][2], proj(cam, ligne(XI, da, dy)))]
    return (cam, e) if tout else np.concatenate(e + [np.array([p[6] * 2, da / .3, dy / .3])])
best = None
for dp in ((0, 0, 0), (30, -20, 20), (-30, 20, -20), (0, -40, 40), (40, 0, 0), (0, 30, 60)):
    s = least_squares(err, np.r_[0, 0, 0, np.array(c0["pos"]) + dp, 0, 0, 0, 188.0, 159.5], x_scale=np.r_[.05, .05, .05, 20, 20, 20, .2, .3, .3, 1, 1], loss="soft_l1", f_scale=4.0, max_nfev=800)
    if best is None or s.cost < best[0]: best = (s.cost, s.x)
c, x = best; cam, E = err(x, True)
if __name__ == "__main__":
    print("cout %.0f pos" % c, cam["pos"], "f %.0f" % cam["f"], "da %.2f dy %.2f, premiere vis ext %.2f, vis int %.2f" % tuple(x[7:11]))
    for n, e in zip(("vis anneau", "joint", "radome", "vis ext", "vis int", "bord ext", "bord int"), E): print("  ", n, np.round(e, 1).tolist())
    C = json.load(open(ICI + "/cams.json")); C["n850b"] = dict(R=cam["R"].tolist(), pos=list(cam["pos"]), f=cam["f"], cx=cam["cx"], cy=cam["cy"], w=W, h=H, local="ref/n850_pod.jpg", da=x[7], dy=x[8]); json.dump(C, open(ICI + "/cams.json", "w"), indent=1)
    L = np.array([(965,440),(985,500),(1050,560),(1100,600),(1150,640),(1200,680),(1270,740),(1320,795),(1370,850),(1410,905),(1440,955),(1440,975)], float); c2 = dict(cam); c2["pos"] = cam["pos"] - np.array([0, x[8], x[7]])
    P = coupe(c2, L, dans_aile, 40, 400, 8000); print("contact sur la peau : s, y, a"); print(np.c_[P[:, 0] - 178, P[:, 1:]])
    d = OR2 - cam["pos"]; d /= np.linalg.norm(d); print("vue X %.2f Y %.2f Z %.2f" % (d @ EX, d @ EY, d @ UR))
    # fente et vis de queue : plan a = cste ? intersection avec le cylindre elliptique approche plus tard ; ici le plan vertical a = -144.5 et le plan median
    for n, q in {"fente haut": (1270, 740), "vis ext": (1267, 783), "vis bas": (1144, 943), "fente bas": (1150, 935), "fente loin": (1072, 965), "vis queue ext": (1414, 990), "vis queue int": (1332, 1000)}.items():
        r = rayon(cam, q)[0]; o = cam["pos"]; t = (178 - o[0]) / r[0]; t2 = (-144.5 - o[2]) / r[2]; print("  ", n, "plan x 178 :", (o + t * r).round(2), " plan a -144.5 :", (o + t2 * r).round(2))

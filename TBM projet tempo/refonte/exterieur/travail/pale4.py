import pale3 as A
from pale3 import *
def bord(r0, signe):
    v = b[(np.abs(s - r0) < .02)]; return v[np.argmax(signe * (v @ et))]
s = b @ er; bas = np.array([bord(r0, -1) for r0 in (.75, .85, .95, 1.05)]); haut = np.array([bord(r0, 1) for r0 in (.75, .85, .95)]); H = np.array([(178, 223), (192, 221), (215, 223), (240, 227), (280, 235), (315, 246), (335, 252.4)], float)
def res(q, w=1.):
    t = q[9]; c = proj(q[:9], rot(np.array([coin1, coin2]), t)) - np.array([(178, 223), (164, 238.5)]); lb = proj(q[:9], rot(bas, t)); dl = (lb[:, 1] - (238.5 + (lb[:, 0] - 164) * (266 - 238.5) / (298 - 164))); lh = proj(q[:9], rot(haut, t)); dh = lh[:, 1] - np.interp(lh[:, 0], H[:, 0], H[:, 1]); return np.r_[w * c.ravel(), w * dl, w * dh]
best = []
for t0 in np.radians((-15, -5, 5, 15)):
    f = lambda q: np.r_[(proj(q[:9], XP) - UP).ravel(), res(q, 1.), q[5] * 100]
    s_ = least_squares(f, np.r_[p0, t0], x_scale=[.1, .1, .1, .1, .1, .05, 300, 200, 200, .1], max_nfev=3000); best.append((s_.cost, s_.x))
q = min(best, key=lambda e: e[0])[1]; print("cout", min(best, key=lambda e: e[0])[0].round(1), "oeil", q[:3].round(3), "angles", np.degrees(q[3:6]).round(1), "focale", q[6].round(0), "azimut", np.degrees(q[9]).round(1), "| panneau : moyen %.1f max %.1f px | pale : moyen %.1f max %.1f px" % (np.abs(proj(q[:9], XP) - UP).mean(), np.abs(proj(q[:9], XP) - UP).max(), np.abs(res(q)).mean(), np.abs(res(q)).max())); np.save("cam2c.npy", q)
Y = rot(X.reshape(-1, 3), q[9]); u = proj(q[:9], Y).reshape(-1, 3, 2); im = Image.new("L", U.size); d = ImageDraw.Draw(im)
for e in u: d.polygon([tuple(z) for z in e], fill=1)
m = np.asarray(im) > 0; e = m ^ (np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1) & m); a = np.asarray(U).copy(); a[e] = (255, 0, 0); Image.fromarray(a).crop((0, 120, 620, 420)).resize((1240, 600), Image.LANCZOS).save(W + "z_pale4.png")

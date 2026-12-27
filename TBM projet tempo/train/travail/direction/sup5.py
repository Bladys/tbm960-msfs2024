"""sup5.py <nom> [npz] [k] : cale la camera sur des cercles (centre, axe, rayon, cadre px) et des points, puis superpose. Relais dans H, le reste dans T."""
from trace import *
A_ = np.linspace(0, 2 * np.pi, 41)[:-1]
def cercle3(c, n, r):
    n = np.array(n, float); n /= np.linalg.norm(n); u = np.cross(n, [1, 0, 0] if abs(n[0]) < .8 else [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(n, u); return np.array(c, float) + r * (np.cos(A_)[:, None] * u + np.sin(A_)[:, None] * w)
P, A, B = (np.array(q, float) for q in (K.RELAIS_P, K.RELAIS_A, K.RELAIS_B)); H1, H0 = np.array([0, .224, 0]), np.array([0, -.224, 0])
CAL = {
 "relais_dessus": dict(photo="steer1_20", noms=["DIR_RELAIS"], repere="H", vue=(0, 1, 0), cadre=(30, 170, 910, 490), cercles=[(P + H1, (0, 1, 0), .52, (727, 859, 314, 447)), (A + H1, (0, 1, 0), .45, (81, 198, 331, 442)), (B + H1, (0, 1, 0), .45, (219, 334, 221, 334))], pts=[]),
 "relais_dessous": dict(photo="steer1_21", noms=["DIR_RELAIS"], repere="H", vue=(0, -1, 0), cadre=(20, 165, 905, 490), cercles=[(P + H0, (0, 1, 0), .52, (62, 202, 299, 438)), (B + H0, (0, 1, 0), .45, (601, 716, 215, 328)), (A + H0, (0, 1, 0), .45, (738, 853, 329, 441))], pts=[]),
}
def caler(c, f=F):
    def res(q):
        T = []
        for ce, n, r, (x0, x1, y0, y1) in c["cercles"]:
            p = proj(cercle3(ce, n, r), q, f); T += [p[:, 0].min() - x0, p[:, 0].max() - x1, p[:, 1].min() - y0, p[:, 1].max() - y1]
        for p3, p2 in c["pts"]:
            e = proj(np.array([p3], float), q, f)[0] - np.array(p2, float); T += [v for v, m in zip(e, p2) if m is not None and np.isfinite(m)]
        return np.array(T)
    C3 = np.array([x[0] for x in c["cercles"]] + [x[0] for x in c["pts"]], float); m = C3.mean(0); best = None
    for r in range(0, 360, 30):
        q = np.array(depart(c["vue"], 10, r), float); q[3:6] -= Ro.from_rotvec(q[:3]).apply(m); s = least_squares(res, q, loss="soft_l1", f_scale=3, max_nfev=300); z = Ro.from_rotvec(s.x[:3]).apply(C3)[:, 2] + s.x[5]
        if (z > .5).all() and (best is None or s.cost < best.cost): best = s
    return best.x, res(best.x)
def trois(photo, L, q, sortie, k, cadre):
    planche(photo, L, q, "tmp5.jpg", k, cadre); im = Image.open(D + "photo/tmp5.jpg").copy(); w = (im.width - 20) // 3; W = Image.new("RGB", (w, 3 * im.height + 12), "white")
    for j in range(3): W.paste(im.crop((j * (w + 10), 0, j * (w + 10) + w, im.height)), (0, j * (im.height + 6)))
    W.save(D + "photo/" + sortie, quality=88); return W.size
if __name__ == "__main__":
    f = sys.argv[2] if len(sys.argv) > 2 else "tout.npz"; k = float(sys.argv[3]) if len(sys.argv) > 3 else 1.6
    for n in sys.argv[1].split(","):
        c = CAL[n]; q, e = caler(c); np.savez(D + "pose_" + n + ".npz", q=q); print(n, "camera", np.round(centre(q), 2), "ecarts", np.round(e, 1).tolist()); print(trois(c["photo"], charge(f, c["noms"], c["repere"]), q, "s5_" + n + ".jpg", k, c["cadre"]))

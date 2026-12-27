import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from recale import *
def cherche(nom, OB, t0, dt=.12, n=6, axe=(None, None)):
    A, D = A1, D1N; N = np.array((.567, .505, .649)); best = []
    for a in np.arange(-math.pi, math.pi, .08):
        X = N * math.cos(a) + np.cross(D, N) * math.sin(a); b = np.cross(D, X)
        for rho in (1.15, 1.25):
            for t in (t0 - dt, t0, t0 + dt):
                U_ = np.arange(-2.6, 2.6, .04); PU = H2S(np.array([A + D * t + X * rho + b * u for u in U_])); c = 0; m = 0; us = {}
                for k, d in OB.items(): E_ = sum(np.linalg.norm(pix(v, PU)[0] - q, axis=1) ** 2 for v, q in d.items()); i = int(np.argmin(E_)); c += E_[i]; us[k] = round(float(U_[i]), 2); m += len(d)
                best.append((math.sqrt(c / m), a, rho, t, us, X, b))
    best.sort(key=lambda z: z[0]); vus = []
    print(nom)
    for q in best:
        if all(abs(q[1] - w) > .35 for w in vus): vus.append(q[1]); print("  err %.1f px angle %.0f rho %.2f t %.2f" % (q[0], math.degrees(q[1]), q[2], q[3]), q[4], "x", np.round(q[5], 2), "vis", np.round(q[6], 2))
        if len(vus) >= n: break
cherche("haut", {"ecrou": {"906": (361.5, 304), "874": (328.5, 362)}, "bout": {"906": (354.1, 286.2), "874": (320, 350.2), "854": (583.5, 822)}}, -2.87)
cherche("bas", {"ecrou": {"906": (259, 500), "874": (235, 520)}, "bout": {"906": (252.5, 484), "874": (225, 507.5), "854": (507.3, 964.7)}}, 1.2)
for nm, t in (("haut", -2.87), ("bas", 1.2)):
    c = A1 + D1N * t; print(nm, {v: np.round(pix(v, H2S(c[None]))[0][0], 1) for v in ("906", "874", "854")})

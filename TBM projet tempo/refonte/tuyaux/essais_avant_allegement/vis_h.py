import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from recale import *
OB = {"ecrou": {"906": (361.5, 304), "874": (328.5, 362)}, "bout": {"906": (354.1, 286.2), "874": (320, 350.2), "854": (583.5, 822)}, "boucle": {"906": (402, 312), "874": (356, 370)}}
e = lambda a: norme(np.array((.567, .505, .649)) * math.cos(a) + np.cross(D1N, np.array((.567, .505, .649))) * math.sin(a))
best = []
for a in np.arange(-math.pi, math.pi, .1):
    for rho in (1.15, 1.2, 1.25, 1.3):
        X = e(a); b = np.cross(D1N, X)
        for t in (-3.0, -2.87, -2.75):
            P = lambda u: A1 + D1N * t + X * rho + b * u; U_ = np.arange(-2.6, 2.6, .04); c = 0; us = {}
            for k in ("ecrou", "bout"):
                E = sum(np.linalg.norm(pix(v, H2S(np.array([P(u) for u in U_])))[0] - q, axis=1) ** 2 for v, q in OB[k].items()); i = int(np.argmin(E)); c += E[i]; us[k] = U_[i]
            best.append((math.sqrt(c / 5), a, rho, t, us, X, b))
best.sort(key=lambda z: z[0])
for q in best[:12]: print("err %.1f px angle %.0f rho %.2f t %.2f" % (q[0], math.degrees(q[1]), q[2], q[3]), {k: round(float(v), 2) for k, v in q[4].items()}, "x", np.round(q[5], 2), "vis", np.round(q[6], 2))

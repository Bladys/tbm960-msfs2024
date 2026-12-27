import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
for px in ((310, 52), (371.8, 67.5), (413.6, 80), (433.6, 100), (446.4, 134)):
    v = pique("980", px)
    if v is None: print(px, "-"); continue
    P = v[0]; q = p980(P[None])[0]; print(px, "H", P.round(2), "e %.2f d %.2f" % v[2:4], "d px / dx", (p980((P + [.5, 0, 0])[None])[0] - q).round(1) * 2, "dy", (p980((P + [0, .5, 0])[None])[0] - q).round(1) * 2, "da", (p980((P + [0, 0, .5])[None])[0] - q).round(1) * 2, "n", v[5].round(2))
q = np.array([K.point(au([s], 0.0)[0])[0] for s in (62, 64, 66, 68, 70, 71, 72, 73, 74, 75, 76, 78)]); print("bord de porte sur la peau", q.round(2).tolist())
for s in (62, 64, 66, 68, 70, 71, 72, 73, 74): h = habit(np.array([s]))[0]; q, w, _ = au([s]); P = np.array([K.point(q + e * w, d)[0] for e, d in h]); print("linteau s", s, "y mini %.2f a x %.2f a %.2f" % (P[:, 1].min(), P[P[:, 1].argmin(), 0], P[0, 2]), P[:, 1].round(2).tolist())

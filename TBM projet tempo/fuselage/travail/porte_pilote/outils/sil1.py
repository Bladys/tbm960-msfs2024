import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
PH = [(280.9, 42.8), (310, 47.7), (340.9, 52.3), (371.8, 56.8), (397.3, 63.2), (413.6, 68.6), (424.5, 76.8), (433.6, 87.7), (440.9, 103.2), (446.4, 123.2), (453.6, 152.3), (462.7, 188.6), (475.5, 228.6), (488.2, 259.5)]
def ecarts(PH, cam="980", f=f_haut):
    T_ = np.gradient(np.array(PH), axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; R = []
    for p, t in zip(PH, T_):
        n = np.array([t[1], -t[0]]); lo, hi = -40.0, 25.0                             # n vers l'exterieur ; lo dedans, hi dehors
        for _ in range(9):
            m = (lo + hi) / 2; q = np.array(p) + m * n; lo, hi = (m, hi) if pique(cam, q, f) is not None else (lo, m)
        q = np.array(p) + lo * n; v = pique(cam, q, f); R.append((p, round(lo, 1), *([round(float(z), 2) for z in v[1:4]] if v else [None] * 3)))
    return R
if __name__ == "__main__":
    for r in ecarts(PH): print("photo", r[0], "ma silhouette a %+.1f px (positif : trop grande)" % r[1], "s", r[2], "e", r[3], "d", r[4])

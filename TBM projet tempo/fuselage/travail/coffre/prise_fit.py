import sys; sys.argv = ["x"]
from prise import *
from scipy.optimize import least_squares
print("camera", np.round(cam.pos, 1)); px = lambda x, y: (X0 + x / k, Y0 + y / k)
O = ovale(3.20, 1.70)[:-1]
def base(Z): X = np.array([1.0, 0, 0]); X = X - (X @ Z) * Z; X /= np.linalg.norm(X); return X, np.cross(Z, X)
for t in (0.5, 1.5, 2.5):
    # centre de l'embouchure : a la profondeur t derriere la peau, sur le rayon vise
    d = cam.rayon([px(584, 540)])[0]; P = cam.pos.copy(); s = np.linspace(40, 260, 4000); Q = P + s[:, None] * d; ys = Q[:, 1]; X_ = np.array([K.CAPOT.point(K.CAPOT.flanc([(a, y)]))[0][0] if -23.4 < y < -13 and -72 < a < -66 else -99 for x, y, a in Q]); i = int(np.argmax(Q[:, 0] < X_)); peau = Q[i]; M0 = peau + t * d
    def res(q):
        Z = np.array([math.cos(q[0]) * math.cos(q[1]), math.sin(q[0]) * math.cos(q[1]), math.sin(q[1])]) if False else np.array([np.cos(q[0]) * np.cos(q[1]), np.sin(q[0]) * np.cos(q[1]), np.sin(q[1])]); X, Y = base(Z); M = M0 + q[2] * np.array([0, 1, 0]) + q[3] * np.array([0, 0, 1]); w = M + O[:, :1] * X + O[:, 1:] * Y; uv = cam.proj(w); u, v = (uv[:, 0] - X0) * k, (uv[:, 1] - Y0) * k; c = cam.proj([M, M - 2.1 * Z]); d_ = (c[1] - c[0]) * k
        return [v.min() - 375, u.max() - 690, v.max() - 708, u.min() - 478, (d_[0] - 45) * .3, (d_[1] + 165) * .3]
    s = least_squares(res, [-.6, .1, 0, 0]); q = s.x; Z = np.array([np.cos(q[0]) * np.cos(q[1]), np.sin(q[0]) * np.cos(q[1]), np.sin(q[1])]); M = M0 + np.array([0, q[2], q[3]]); print("prof", t, "peau", np.round(peau, 2), "bouche", np.round(M, 2), "Z", np.round(Z, 3), "ecarts px (x11)", np.round(res(q), 1))
    if t == 1.5: trace([(tuple(M - 2.125 * Z), tuple(Z), 0), (tuple(M - 2.125 * Z), tuple(Z), -12)])

import pickle
from vraie import *
from scipy.optimize import least_squares
R = pickle.load(open(W + "compo_FUSELAGE.pkl", "rb")); S0 = Scene(["FUSELAGE"], FERME, q=64, livree=None)
def V(n): g = np.array([p["noeud"].startswith(n) for p in S0.pieces])[S0.M]; return S0.P[g].reshape(-1, 3)
coin = lambda X, d: X[np.argmax(X @ np.array(d, float))].round(4)
tb = V("QUEUE_TAB_DIR"); print("tab bas arriere", coin(tb, (0, -1, -1)), coin(tb, (0, -1, -.3)), "haut arriere", coin(tb, (0, 1, -1)))
def boite(lo, hi, d, mat=None):
    X = S0.P.reshape(-1, 3); g = ((X >= np.array(lo)) & (X <= np.array(hi))).all(1); return coin(X[g], d)
nav_ar = boite((.12, 1.6, -9.4), (.8, 2.3, -8.5), (1, 0, -.6)); nav_av = boite((.12, 1.6, -9.4), (.8, 2.3, -8.5), (1, 0, 1)); print("lame NAV", nav_ar, nav_av)
qv_ar = boite((.12, -.8, -8.3), (.5, -.05, -6.5), (0, -.35, -1)); qv_ht = boite((.12, -.8, -8.3), (.5, -.05, -6.5), (0, .6, -1)); print("quille", qv_ar, qv_ht)

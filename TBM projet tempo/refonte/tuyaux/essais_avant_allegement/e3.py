from atelier import *
import pieces_alentour as PA
def n_(vue, c, ax):
    cs = H2S(np.asarray(c)[None])[0]; v = cs - mire.oeil(vue); v = np.array([v[0], v[1], -v[2]]); n = norme(np.cross(ax, v)); return n if n[1] > 0 else -n
def dec(c, ax, m, ridge=.05):
    A = np.array([n_(v, c, ax) for v in m]); b = np.array(list(m.values())); d = np.linalg.solve(A.T @ A + ridge * np.eye(3), A.T @ b); print("decalage H", np.round(d, 3), "reste", np.round(A @ d - b, 3)); return d
if __name__ == "__main__": dec(PA.C1 + PA.D1 * 3.2, PA.D1, {"906": -.08, "874": -.19})

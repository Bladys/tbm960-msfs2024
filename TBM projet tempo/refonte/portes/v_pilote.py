import json
from rendu import *
from points import matrices
Q0, Q1 = matrices("FUSELAGE", dict(PORTE_PILOTE=5.33), "PORTE_PILOTE"); E = Q1 @ np.linalg.inv(Q0); R3 = E[:3, :3]
c = E[:3, :3] @ np.array([.57, .20, -3.29]) + E[:3, 3]; n = R3 @ np.array([-1., 0, 0]); h = R3 @ np.array([0, 1., 0])
S = charge(["FUSELAGE", "COCKPIT"])
if __name__ == "__main__":
    K = vers(c + 1.75 * n, c, h, .335)
    im, Q = rend(S, K, 1200, 1200, ICI + "v_pilote_dedans.png", soleil=(.7, .6, -.4), force=.9); noms(S, Q, .003)

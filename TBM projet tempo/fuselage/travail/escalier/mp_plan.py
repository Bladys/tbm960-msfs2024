# -*- coding: utf-8 -*-
"""plan de cote du marchepied : profils poses releves et deplies, avec les voisins coupes dans des plans a = cte.  mp_plan.py [aM xs] """
import sys, numpy as np, coupe as K
sys.path.insert(0, "../../src"); import surface_fuselage as S
rot = lambda t: np.array([[np.cos(np.radians(t)), -np.sin(np.radians(t))], [np.sin(np.radians(t)), np.cos(np.radians(t))]])
d = dict(zip(["aM","E1","E2","xs","ys","ls","xd","yd","ld","p","q","c2","b2","b3","bend","L3","h","R","xo"], np.load("joint_0.1.npy")))
if len(sys.argv) > 2: da = float(sys.argv[1]); d["aM"] += da; d["xs"] += 3.23 * da; d["xd"] += 1.96 * da
P2s, P2d, P1 = np.array([d["xs"], d["ys"]]), np.array([d["xd"], d["yd"]]), np.array([d["p"], d["q"]]); Rs, Rd = rot(d["ls"]), rot(180 - d["ld"])
M = Rd @ Rs.T; A = np.linalg.solve(np.eye(2) - M, P2d - M @ P2s); cours = np.degrees(np.arctan2(M[1,0], M[0,0])) - 360; print("aM %.2f  axe A (%.3f;%.3f) course %.2f  P2 releve %s deplie %s" % (d["aM"], *A, cours, np.round(P2s,2), np.round(P2d,2)))
Af = Rs.T @ (A - P2s); print("axe dans le repere du montant", np.round(Af, 3))
haut = [(-.37,-10.35),(-.37,0)] + [(.37*np.cos(t), .37*np.sin(t)) for t in np.radians(np.arange(170,20,-15))] + [(.77,-.92)] + [(P1[0]+.5*np.cos(t), P1[1]+.5*np.sin(t)) for t in np.radians(np.arange(45,-60,-15))] + [(.52,-2.6),(.52,-10.35)]
s = lambda t: np.array([-np.sin(np.radians(t)), -np.cos(np.radians(t))]); n = lambda t: np.array([np.cos(np.radians(t)), -np.sin(np.radians(t))])
I0 = np.array([-d["c2"], -1.2]); I1 = I0 + s(d["b2"])*(d["bend"]-1.2); I2 = I1 + s(d["b3"])*(d["L3"]+.35); h = d["h"]; X2 = I2 + n(d["b3"])*h; X1 = I1 + n((d["b2"]+d["b3"])/2)*h; X0 = I0 + n(d["b2"])*h
bas = [(.34*np.cos(t), .34*np.sin(t)) for t in np.radians(np.arange(20,150,15))] + [tuple(I0), tuple(I1), tuple(I2), tuple(X2), tuple(X1), tuple(X0)]
bas = np.array(bas); haut = np.array(haut)
def pose(C, R, o): return [tuple(R @ q + o) for q in np.asarray(C)]
rel_h, dep_h = pose(haut, Rs, P2s), pose(haut, Rd, P2d); P1s, P1d = Rs @ P1 + P2s, Rd @ P1 + P2d; rel_b, dep_b = pose(bas, Rs, P1s), pose(bas, rot(d["R"]), P1d)
tr = (I2 + X2)/2 + s(d["b3"])*(-.35); print("barreau releve", np.round(Rs @ tr + P1s, 2), "deplie", np.round(rot(d["R"]) @ tr + P1d, 2)); print("P1 releve", np.round(P1s,2), "deplie", np.round(P1d,2)); print("x max releve %.2f, x min releve %.2f" % (max(q[0] for q in rel_h), min(q[0] for q in rel_b)))
if __name__ == "__main__":
    V = K.charge("voisins.npz"); 
    for nom, a, fen, C in (("releve", d["aM"]-2.06, (17,-13,28,3), [(rel_h,(0,0,0),True),(rel_b,(200,0,0),True)]), ("releve2", d["aM"]+2.06, (17,-13,28,3), [(rel_h,(0,0,0),True),(rel_b,(200,0,0),True)]), ("deplie", d["aM"]-2.06, (15,-32,32,-9), [(dep_h,(0,0,0),True),(dep_b,(200,0,0),True)])):
        peau = [(float(S.flanc(y, a)[0]), float(y)) for y in np.arange(-24, 3, .5)]; L = [(n_, K.segments(v, t, (0,0,a), (1,0,0), (0,1,0))) for n_, g, m, v, t in V if not (nom == "deplie" and n_.startswith("PP_P"))]
        cr = [([(A[0]-.2,A[1]),(A[0]+.2,A[1])],(255,0,255),False),([(A[0],A[1]-.2),(A[0],A[1]+.2)],(255,0,255),False)]
        K.trace([(n_,s_) for n_,s_ in L if len(s_)], "mp_%s.png" % nom, fen, 70 if nom != "deplie" else 45, "a = %.2f" % a, C + cr + [(peau,(0,140,255),False)])

import sys, os, numpy as np
sys.dont_write_bytecode = True
SF = sys.argv[1]; NPZ = sys.argv[2]
sys.path.insert(0, SF); sys.path.insert(0, os.path.dirname(SF))
import cotes_fuselage as F, surface_fuselage as S
Z = np.load(NPZ); noms = list(Z["noms"])
print("x_escalier et x peau")
for y in (-17.6, -17, -16, -15, -14, -13, -12, -10, -6, 0, 5, 8):
    print(y, [round(float(F.x_escalier(y, a)), 2) for a in (-201, -204, -208, -212, -216, -219)], [round(float(S.flanc(np.array([y]), np.array([a]), 1)[0, 0]), 2) for a in (-201, -208, -216, -219)])
print("escalier reel : x maxi par tranche de y")
P = np.concatenate([Z["V%d" % i] for i, n in enumerate(noms) if str(n).startswith("ESC_")])
# points echantillonnes sur les triangles
Q = []
for i, n in enumerate(noms):
    if str(n).startswith("ESC_"):
        V, T = Z["V%d" % i], Z["T%d" % i]
        for w in ((1, 0, 0), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (1 / 3, 1 / 3, 1 / 3), (.75, .25, 0), (.25, .75, 0), (0, .25, .75), (0, .75, .25)): Q.append(V[T[:, 0]] * w[0] + V[T[:, 1]] * w[1] + V[T[:, 2]] * w[2])
Q = np.concatenate(Q)
for y in np.arange(-17.75, 9, 1.0):
    m = np.abs(Q[:, 1] - y) < .5
    if m.any(): q = Q[m]; k = q[:, 0].argmax(); print(round(y, 2), "x max %.2f a %.1f ; a de %.1f a %.1f" % (q[k, 0], q[k, 2], q[:, 2].min(), q[:, 2].max()))

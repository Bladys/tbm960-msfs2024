import io, contextlib, sys, math
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
for s, e in Q.VIS_DOREES: P = K.point(au([s], e)[0], float(Q.d_bride(s)) - .1); print("vis doree s %.2f" % s, p330(P).round(0)[0])
z = np.load("c330.npz"); print({k: z[k].tolist() for k in z.files})
z = np.load("c330_ancien.npz"); print({k: z[k].tolist() for k in z.files})

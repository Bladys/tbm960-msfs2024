import io, contextlib, sys, math
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *
print(au.__module__, Q.au.__module__, au is Q.au, "TOUR", Q.TOUR)
P = np.array([[s, *Q.K.point(Q.au([s], -1.06)[0], float(Q.d_bride(s)))[0]] for s in (87.23, 98.64, 101.8, 108.82)]); print(P.round(3))
P = np.array([[s, *K.point(au([s], -1.06)[0], float(Q.d_bride(s)))[0]] for s in (87.23, 98.64, 101.8, 108.82)]); print(P.round(3))
print("rep_peau", Q.rep_peau(Q.au([98.64], -1.06)[0], float(Q.d_bride(98.64)), dedans=True)[0].round(3))

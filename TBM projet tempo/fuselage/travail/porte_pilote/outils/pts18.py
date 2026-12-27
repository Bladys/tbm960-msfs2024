import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
import pieces_fus_porte_pilote as Q
def P_(s, e, d): q, w, _ = Q.au([s], e); return K.point(q, d)[0]
print("projection t980 / n330 de l'avant et du bas : tole (e -.07, d 0), tube ext (e -.06, d d_tube), tube creux, bride, garniture")
for s in list(range(97, 121, 2)) + [1, 3, 5, 7, 9, 11, 13]:
    dt = float(Q.d_tube(s % Q.TOUR)); db = float(Q.d_bride(s % Q.TOUR)); L = []
    for e, d in ((-.07, 0.0), (-.06, dt), (-.36, dt - .28), (-.66, dt), (-.70, db)):
        H = P_(s, e, d); a, b = p980(H[None])[0], p330(H[None])[0]; L.append("(%4.0f %4.0f | %4.0f %4.0f)" % (*a[:2], *b[:2]))
    print("s %5.1f d_tube %.2f" % (s, dt), " ".join(L))

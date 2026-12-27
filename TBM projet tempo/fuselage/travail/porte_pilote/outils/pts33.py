import io, contextlib, sys, time
t0 = time.time()
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
import pieces_fus_porte_pilote as Q
print("table", round(time.time() - t0, 1), "s")
# aretes mesurees contre modele : distance signee du champ (negatif : la matiere depasse)
A = [(98.8,-1.26,-3.52),(100,-1.19,-3.79),(101.4,-1.17,-4.08),(102.4,-1.13,-4.31),(103.2,-1.12,-4.46),(104.4,-1.10,-4.60)]
P1 = [(106.2,-1.54,-5.01),(107,-1.52,-5.05),(108,-1.40,-4.97),(109.8,-1.35,-5.04),(110.8,-1.28,-5.07),(111.4,-1.32,-5.01)]
P2 = [(114.0,-1.26,-4.00),(116.0,-1.14,-3.86),(117.4,-1.06,-3.71),(118.8,-1.03,-3.56),(119.8,-1.05,-3.41),(0.4,-1.08,-3.31),(1.6,-1.04,-3.09),(2.8,-.80,-2.89),(3.7,-.62,-2.71),(4.5,-.45,-2.60)]
P3 = [(10.3,-.58,-2.96),(8.5,-.42,-2.95),(5.9,-.21,-2.93),(4.9,-.31,-2.95),(4.2,-.37,-2.97)]
pt = lambda s, e, d: K.point(au([s], e)[0], d)[0]
for n, L, f in (("claire", A, f_haut), ("panneau haut", P1, f_bas), ("panneau bas", P2, f_bas), ("bas", P3, f_bas)):
    print(n, " ".join("%.1f:%+.2f" % (s, f(pt(s, e, d)[None])[0]) for s, e, d in L))
# pene avant : rayons n330 sur le chant
for n, px in (("g", (855/3 - 71.09, 460/3 + 39.69)), ("d", (1160/3 - 71.09, 585/3 + 39.69)), ("pene g", (965/3 - 71.09, 505/3 + 39.69)), ("pene d", (1105/3 - 71.09, 560/3 + 39.69)), ("point voyant", (858/3-71.09, 727/3+39.69))):
    o, r = ray2("330", np.array(px, float)); t = np.arange(80, 200, .02); g = f_haut(o + t[:, None] * r); i = np.nonzero(g <= 0)[0]
    if len(i): p = o + t[i[0]] * r; print("pene av", n, p.round(2), info(p), "s", round(s_ex(p), 2))

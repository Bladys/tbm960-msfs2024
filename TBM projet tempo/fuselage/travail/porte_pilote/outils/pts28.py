import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
def plan_y(px, y, cam="980"): o, r = ray2(cam, px); t = (y - o[1]) / r[1]; return o + t * r
for n, px, Y in (("eclat bas", (563, 888), (-2.6, -2.9)), ("fin eclat droite", (599, 888), (-2.6, -2.9)), ("eclat haut", (577, 849), (-1.3, -1.5)), ("haut droite", (597, 852), (-1.3, -1.5)), ("levre g", (566, 904), (-3.5, -3.7)), ("levre d", (596, 900), (-3.4, -3.6)), ("pointe", (573, 924), (-3.6, -4.2))):
    print(n, px, " ".join("y %.1f : x %.2f a %.2f" % (y, *plan_y(px, y)[[0, 2]]) for y in Y))
E = lambda P: p980(np.array([P]))[0].round(0)
print("arete av du renfoncement dans t980", [E(P).tolist() for P in ((22.2, 0, -119.1), (22.2, -1.2, -118.85), (22.2, -2.6, -118.65), (22.3, -3.45, -118.8), (22.35, -3.7, -119.4), (22.5, -3.62, -121), (22.6, -3.55, -123))])
print("arete face principale", [E(P).tolist() for P in ((20.5, 0, -125.2), (20.5, -2, -125.2), (20.5, -4, -125.2), (20.5, -6, -125.2), (20.5, -8.3, -125.2))])
for x in (22.6, 23.0, 23.5): print("tole x", x, [E(P).tolist() for P in ((x, -1.4, -119.0), (x, -1.4, -122), (x, -2.85, -119.0), (x, -2.85, -122))])

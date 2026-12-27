import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
def plan(px, x, cam="330"):
    o, d = ray(cam, px); t = (x - o[0]) / d[0]; return (o + t * d).round(2)
for n, px in (("ouverture hg", (160, 1025)), ("hd", (462, 985)), ("levre g", (205, 1188)), ("levre d", (482, 1138)), ("coin d bas", (492, 1120))): print(n, "x 22.97 ->", plan(px, 22.97))
for n, px in (("plaque hg", (290, 1093)), ("plaque hd", (468, 1058)), ("rainure g", (298, 1142)), ("rainure d", (490, 1108)), ("plaque bg", (305, 1150)), ("plaque bd", (490, 1118)), ("plaque gauche sombre haut", (235, 1095)), ("bas", (240, 1165))): print(n, [plan(px, x).tolist() for x in (23.3, 23.8, 24.3)])

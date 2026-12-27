import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from relief_test import *; from cam980 import p980, r980; from crete2 import ray
print("rendu"); [print(p, ray(r980, p, (-1.5, -2.2, -3.0, -3.6))) for p in ((400, 68), (424, 78), (438, 87), (446, 113), (468, 193))]
print("photo"); [print(p, ray(r980, p, (-1.5, -2.2, -3.0, -3.6))) for p in ((343, 57), (390, 64), (417, 77), (432, 93), (441, 120), (457, 163), (483, 247))]
# contour de la porte pres du coin : s -> px t980 pour e = 0, d = -3.6 et direction du contour
for s in (66, 68, 69, 70, 71, 72, 73, 74, 76): q, w, t = au([s], 0.0); P = K.flanc(q, -3.6); print("s", s, "u a", q[0].round(2), "normale", w[0].round(2), "px", p980(P).round(0).tolist())

from face import *
for v in ("a08", "ia07gt"):
    for Y in ((12.3, 11, 9, 7.8) if v == "a08" else (7.8, 6.9, 4.7, 2, 0)):
        a = [m.proj(v + s, [[0, Y, 0], [1, Y, 0], [0, Y, 2.5], [1, Y, 2.5]], "COULISSANT") for s in ("", "_f")]; print(v, "Y", Y, "| ancienne x0(Z0) %.1f px/in %.1f y %.1f ; x0(Z2.5) %.1f px/in %.1f y %.1f" % (a[0][0, 0], a[0][1, 0] - a[0][0, 0], a[0][0, 1], a[0][2, 0], a[0][3, 0] - a[0][2, 0], a[0][2, 1]), "| nouvelle x0 %.1f px/in %.1f y %.1f ; %.1f %.1f %.1f" % (a[1][0, 0], a[1][1, 0] - a[1][0, 0], a[1][0, 1], a[1][2, 0], a[1][3, 0] - a[1][2, 0], a[1][2, 1]))

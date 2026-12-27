from trace import *
L = []
for n, c0, e in (("3l95vt", (3.78, 27.6, 2.6), 6), ("3l95vt", (-3.78, 27.6, 2.6), 6), ("28kemb", (3.6, 27.2, 2.4), 6), ("gar_haut", (3.78, 27.6, 2.6), 14)):
    V = Vue(n, float(e)); s = np.linalg.norm(V.px([c0])[0] - V.px([(c0[0], c0[1] + 1, c0[2])])[0]) / e; V.cercle_x(c0[0], 27.3, 1.75, .92); c = V.px([c0])[0] / e; q = 2.6 * s; b = (c[0] - q, c[1] - q, c[0] + q, c[1] + q); L.append(V.im.crop([int(a * e) for a in b]).resize((900, 900), Image.LANCZOS)); print(n, "px/in", s, c)
im = Image.new("RGB", (1806, 1806))
for i, q in enumerate(L): im.paste(q, (i % 2 * 906, i // 2 * 906))
im.save(TR + "/travail/corps/ref/t_22.jpg", quality=90)

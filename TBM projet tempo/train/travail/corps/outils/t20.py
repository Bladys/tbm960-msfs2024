from trace import *
L = []
for n, c0, e, q in (("ydy4d3", (1.5, 21.95, 2.55), 8, 1.9), ("wg3kyn", (1.5, 21.95, 2.55), 8, 1.9), ("lksn93", (-3, 21.95, 2.55), 8, 1.9), ("ydy4d3", (2.6, 15.8, .4), 8, 2.0)):
    V = Vue(n, float(e)); c = V.px([c0])[0] / e; s = np.linalg.norm(V.px([c0])[0] - V.px([(c0[0], c0[1] + 1, c0[2])])[0]) / e; d = q * s; b = (c[0] - d, c[1] - d, c[0] + d, c[1] + d); L.append(V.im.crop([int(a * e) for a in b]).resize((900, 900), Image.LANCZOS)); print(n, "px/in", s)
im = Image.new("RGB", (1806, 1806))
for i, q in enumerate(L): im.paste(q, (i % 2 * 906, i // 2 * 906))
im.save(TR + "/travail/corps/ref/t_20.jpg", quality=90)

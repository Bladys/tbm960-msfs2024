from trace import *
L = []
for n, c0, q in (("lksn93", (-4.8, 21.95, 2.55), 2.2), ("hx0frf", (-4.8, 21.95, 2.55), 2.2), ("lksn93", (-3.0, 20.5, 1.0), 5.0), ("lksn93", (-5.9, 27.3, 1.75), 3.0)):
    V = Vue(n, 1.0); s = np.linalg.norm(V.px([c0])[0] - V.px([(c0[0], c0[1] + 1, c0[2])])[0]); c = V.px([c0])[0]; w = q * s; b = [int(v) for v in (c[0] - w, c[1] - w, c[0] + w, c[1] + w)]; L.append(V.im.crop(b).resize((900, 900), Image.LANCZOS)); print(n, V.im.size, "px/in", s, c)
im = Image.new("RGB", (1806, 1806))
for i, q in enumerate(L): im.paste(q, (i % 2 * 906, i // 2 * 906))
im.save(TR + "/travail/corps/ref/t_25.jpg", quality=90)

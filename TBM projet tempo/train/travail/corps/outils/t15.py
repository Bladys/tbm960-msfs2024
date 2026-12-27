from trace import *
L = []
for n, sx, e in (("lksn93", -1, 6), ("ydy4d3", 1, 6)):
    V = Vue(n, float(e)); 
    for z in (2.0, 2.25, 2.45, 2.7, 2.85): V.ligne([(sx * 2.2, 14.3, z), (sx * 2.2, 15.4, z)], (0, 255, 60) if z != 2.45 else (255, 200, 0), 1, "%.2f" % z)
    for y in (14.4, 14.5, 15.16, 15.32): V.ligne([(sx * 2.2, y, 1.5), (sx * 2.2, y, 3.0)], (255, 0, 255), 1, "%.2f" % y)
    c = V.px([(sx * 2.2, 14.9, 2.0)])[0] / e; s = np.linalg.norm(V.px([(sx * 2.2, 14, 2)])[0] - V.px([(sx * 2.2, 15, 2)])[0]); print(n, "px/in", s / e, "agrandi", s)
    q = 1.9 * s / e; b = (c[0] - q, c[1] - q * .9, c[0] + q, c[1] + q * .9); im = V.im.crop([int(a * e) for a in b]); W2 = Vue(n, float(e)); im2 = W2.im.crop([int(a * e) for a in b]); k = 900 / im.height; L += [im2.resize((int(im.width * k), 900), Image.LANCZOS), im.resize((int(im.width * k), 900), Image.LANCZOS)]
im = Image.new("RGB", (max(L[0].width + L[1].width, L[2].width + L[3].width) + 6, 1806))
im.paste(L[0], (0, 0)); im.paste(L[1], (L[0].width + 6, 0)); im.paste(L[2], (0, 906)); im.paste(L[3], (L[2].width + 6, 906)); im.save(TR + "/travail/corps/ref/t_15.jpg", quality=90); print(im.size)

from tracef import *
L = []
for k in "FAB":
    V = VueF(k, 1); p, q = V.px([(0, 21, 2), (0, 22, 2)]); s = np.linalg.norm(p - q); V = VueF(k, 190 / s); print(k, s * V.w0 / 1280)
    im = V.coupe((-.4, 21.6, 2.2), 1300, 1300); a = V.px([(0, 20, 0), (0, 24, 0)]); d = a[1] - a[0]; ang = np.degrees(np.arctan2(d[0], -d[1])); im = im.rotate(ang, Image.BICUBIC).crop((180, 200, 1120, 1100)); L.append(im)
im = Image.new("RGB", (940 * 3 + 16, 900))
for i, q in enumerate(L): im.paste(q, (i * 948, 0))
im.save(W + "/train/travail/corps/ref/t_11.jpg", quality=90); print(im.size)

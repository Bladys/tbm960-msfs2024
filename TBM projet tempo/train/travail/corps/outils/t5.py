from tracef import *
L = []; TR = len(sys.argv) < 2
for k in "FRAB":
    V = VueF(k, 1); p, q = V.px([(0, 15.5, 0), (0, 16.5, 0)]); s = np.linalg.norm(p - q); V = VueF(k, 118 / s)
    if TR:
        for y, r, c in ((14.2, 2.2, (0, 255, 60)), (14.2, 2.45, (255, 230, 0)), (15.2, 2.45, (255, 230, 0)), (16.2, 2.05, (255, 60, 255)), (17.2, 2.05, (255, 60, 255)), (18.2, 1.87, (0, 200, 255))): V.cercle(y, r, c)
    im = V.coupe((0, 15.6, 0), 1400, 1400); a = V.px([(0, 14, 0), (0, 19, 0)]); d = a[1] - a[0]; ang = np.degrees(np.arctan2(d[0], -d[1])); im = im.rotate(ang, Image.BICUBIC).crop((220, 320, 1180, 1080)); L.append(im)
im = Image.new("RGB", (1928, 1528))
for i, q in enumerate(L): im.paste(q, ((i % 2) * 968, (i // 2) * 768))
im.save(W + "/train/travail/corps/ref/t_5.jpg", quality=90)

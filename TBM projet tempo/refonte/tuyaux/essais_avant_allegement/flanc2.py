from flanc import *
k = 200
for v, z in (("877", (60.2, 62.0, -.02, .62)), ("877", (56.3, 58.9, -4.2, -1.9)), ("906", (56.3, 58.9, -4.2, -1.9)), ("877", (59.6, 61.6, -3.6, -1.6))):
    i = redresse(v, Image.open(VD + "v%s.png" % v), 22.68, *z, k); a = np.asarray(i.convert("L"), float); a = a - a.mean(); w = np.hanning(a.shape[0])[:, None] * np.hanning(a.shape[1]); f = np.abs(np.fft.fftshift(np.fft.fft2(a * w, (1024, 1024)))); fy, fx = np.meshgrid(np.fft.fftshift(np.fft.fftfreq(1024)) * k, np.fft.fftshift(np.fft.fftfreq(1024)) * k, indexing="ij")
    f[(np.hypot(fx, fy) < 3) | (np.hypot(fx, fy) > 16)] = 0; f[(fy < 0) | ((fy == 0) & (fx < 0))] = 0; L = []
    for _ in range(6):
        j = np.unravel_index(np.argmax(f), f.shape); L.append((round(float(fx[j]), 2), round(float(fy[j]), 2), int(f[j] / 100))); f[np.hypot(fx - fx[j], fy - fy[j]) < 1.0] = 0
    print(v, z, "pics (cycles par pouce, en longueur, en hauteur, force)", L)
i = [redresse(v, Image.open(VD + "v%s.png" % v), 22.68, *z, 300) for v, z in (("877", (60.0, 62.0, -.9, .7)), ("877", (57.0, 59.6, -4.0, -2.4)), ("906", (55.7, 57.7, .1, 1.7)))]
o = Image.new("RGB", (sum(q.width for q in i) + 20, i[0].height), "white"); x = 0
for q in i: o.paste(q, (x, 0)); x += q.width + 10
o.save(REF + "flanc2.jpg", quality=92); print(o.size)

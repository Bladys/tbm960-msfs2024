from cercles import *
b0, b1 = PA._bas(47.2), PA._bas(37.4); B = b1 - b0
def fig(nom, vues, P0, ax, TR, dy=0, dx=0):
    ims = []
    for v, b, z in vues:
        T_ = [(cer(P0, ax, t, R, dy, dx), col[i % 7], 1) for i, (t, R) in enumerate(TR)]; f = REF + "_%s_%s.png" % (nom, v); M_(v, f, T_, b, z, .75); ims.append(Image.open(f))
    H = max(i.height for i in ims); o = Image.new("RGB", (sum(i.width + 4 for i in ims), H), "white"); x = 0
    for i in ims: o.paste(i, (x, 0)); x += i.width + 4
    o.save(REF + "c_%s.jpg" % nom, quality=93); print(nom, o.size)
col = ["#ff3030", "#ff9900", "#ffff00", "#30ff30", "#00ffff", "#4080ff", "#ff40ff"]
if __name__ == "__main__":
    fig("grosV", (("906", (1380, 360, 1640, 720), 3.2), ("874", (930, 520, 1200, 780), 3.6)), C2, Z, [(8.0, 1.2), (8.4, 1.2), (8.8, 1.2), (9.2, 1.13), (9.6, .95), (10.2, .95)])
    fig("bas", (("906", (350, 1040, 800, 1420), 2.2), ("874", (190, 920, 600, 1290), 2.4)), b0, B, [(.05, .62), (1.18, .58), (1.85, .75), (2.75, .75), (3.95, .82), (4.95, .84), (5.95, .75), (6.88, .75)])
    fig("rot1", (("906", (170, 480, 400, 720), 3.6), ("874", (160, 540, 340, 720), 4.4)), PA.C1, PA.D1, [(1.0, 1.0), (1.55, 1.0), (2.08, .8), (2.52, .9), (3.35, 1.19), (4.1, 1.02), (4.8, .69)])

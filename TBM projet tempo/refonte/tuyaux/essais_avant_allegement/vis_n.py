from quadrille import *
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from recale import *
if __name__ == "__main__":
    for po in (.6, 1.5):
        cale("V vanne haut", A1, D1N, {"ecrou": {"906": ("px", 360.2, 307.5), "874": ("px", 327.7, 365.5)}, "bout": {"906": ("px", 354.1, 286.2), "874": ("px", 320, 350.2)}}, (0, 1.2, -2.87), poids=po)
        cale("V vanne bas", A1, D1N, {"bout": {"906": ("px", 249.4, 484.4), "874": ("px", 228.5, 509)}, "ecrou": {"906": ("px", 259.6, 501.3), "874": ("px", 234.5, 521.2)}}, (0, 1.17, 1.16), poids=po)
    a = lambda v, c, z: (quadrille(v, c, z, REF + "kv_%s_%d.jpg" % (v, c[0]), 25, .75), REF + "kv_%s_%d.jpg" % (v, c[0]))[1]
    L_ = [a("906", (330, 265, 480, 375), 6), a("874", (295, 330, 430, 430), 6.6), a("906", (230, 465, 340, 575), 6), a("874", (210, 490, 310, 580), 6.6), a("854", (570, 810, 680, 900), 6), a("854", (500, 950, 590, 1040), 6)]
    ims = [Image.open(p) for p in L_]; W = 3 * 900; H = 0; o = Image.new("RGB", (1840, 1500), "white"); x = y = h = 0
    for i in ims:
        if x + i.width > 1840: x, y, h = 0, y + h + 6, 0
        o.paste(i, (x, y)); x += i.width + 6; h = max(h, i.height)
    o.crop((0, 0, 1840, y + h)).save(REF + "kv.jpg", quality=93); print(y + h)

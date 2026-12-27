import sys; sys.argv = ["x"]
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail")
import ortho as O
from PIL import Image, ImageDraw
def bord(im, u0, v1, e, pas=5):
    """graduations seulement sur les bords"""
    W, H = im.size; S = Image.new("RGB", (W + 44, H + 20), "white"); S.paste(im, (44, 20)); d = ImageDraw.Draw(S)
    import numpy as np
    for u in np.arange(np.ceil(u0 / pas) * pas, u0 + W / e, pas): x = 44 + (u - u0) * e; d.line([(x, 12), (x, 24)], fill="red"); d.text((x - 10, 0), "%g" % u, font=O.F, fill="black")
    for v in np.arange(np.ceil((v1 - H / e) / pas) * pas, v1, pas): y = 20 + (v1 - v) * e; d.line([(36, y), (48, y)], fill="red"); d.text((2, y - 7), "%g" % v, font=O.F, fill="black")
    return S
def loupe(k, pl, u0, u1, v0, v1, e, s, g=1., h=0., pas=5):
    im = bord(O.ortho(k, pl, u0, u1, v0, v1, e, h, g), u0, v1, e, pas); im.save(O.ICI + s); return im
def cote(ims, s):
    W = sum(i.width for i in ims) + 10 * (len(ims) - 1); H = max(i.height for i in ims); S = Image.new("RGB", (W, H), "white"); x = 0
    for i in ims: S.paste(i, (x, 0)); x += i.width + 10
    S.save(O.ICI + s); print(s, S.size)

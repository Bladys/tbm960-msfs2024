import sys, os
sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0, W + "/relecture_nez/train"); sys.argv = ["x"]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from tube_fit2 import *
from PIL import ImageDraw, Image
import numpy as np
q = lambda x, y: (x, y - .0, -93.121 + (y + 23.0) * -.00987 * -1 * -1)
L = [(-6.62, -20.15), (-3.72, -20.15), (-3.52, -20.32), (-2.52, -24.42), (7.30, -24.42), (7.30, -25.6), (-6.62, -25.6)]
V = [(-6.35, -23.72), (-3.02, -23.72), (-6.25, -20.6), (-4.15, -20.55), (-6.25, -25.05), (-2.6, -24.95), (.9, -24.95), (-3.05, -21.9)]
t = np.linspace(0, 2 * np.pi, 60)
out = []
for m in ("1899", "1872"):
    cam = CC[m]; im = cam.im.convert("RGB"); a = np.asarray(im).astype(float) / 255; im = Image.fromarray((255 * np.clip(a * 1.35, 0, 1) ** .7).astype("uint8")); g = ImageDraw.Draw(im)
    def tr(P, c, w=2): p = cam.pj(np.array(P, float)); g.line([tuple(r[:2]) for r in p], fill=c, width=w)
    tr([q(*p) for p in L + L[:1]], (0, 255, 0)); e = lambda y, r: [q(-4.38 + r * np.cos(k), y + r * np.sin(k)) for k in t]
    tr(e(-23.0, 1.0), (255, 0, 0)); tr(e(-24.0, 1.0), (0, 255, 255)); tr(e(-24.0, .58), (0, 255, 255)); tr(e(-24.2, .58), (255, 255, 0))
    for v in V: tr([q(v[0] + .1 * np.cos(k), v[1] + .1 * np.sin(k)) for k in t], (255, 128, 0))
    print(m, im.size); out.append(im)
h = 900; out = [i.resize((int(i.width * h / i.height), h), Image.LANCZOS) for i in out]; o = Image.new("RGB", (sum(i.width for i in out) + 8, h)); x = 0
for i in out: o.paste(i, (x, 0)); x += i.width + 8
o.save("../vues/p_lplaque.png"); print(o.size)

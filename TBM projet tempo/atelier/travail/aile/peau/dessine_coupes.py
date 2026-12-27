import sys; sys.dont_write_bytecode=True
sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
import numpy as np, cotes_aile as G
from PIL import Image, ImageDraw
O = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau/"; D = np.load(O + "coupes.npz")
W, H = 1700, 1500; im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
def bloc(x0, y0, w, h, S, box, plan):
    u0, v0, u1, v1 = box; k = min(w / (u1 - u0), h / (v1 - v0)); T = lambda q: (x0 + (q[0] - u0) * k, y0 + h - (q[1] - v0) * k)
    for u in np.arange(np.ceil(u0), u1): d.line([T((u, v0)), T((u, v1))], fill=(230, 230, 230)); d.text(T((u, v0 + .15)), "%d" % u, fill=(120, 120, 120))
    for v in np.arange(np.ceil(v0), v1): d.line([T((u0, v)), T((u1, v))], fill=(230, 230, 230)); d.text(T((u0 + .02, v)), "%d" % v, fill=(120, 120, 120))
    for s, c, l in S:
        for a, b in s: a, b = plan(a), plan(b); d.line([T(a), T(b)], fill=c, width=l)
za = lambda q: (q[2], q[1]); xa = lambda q: (q[2], q[0])
bloc(20, 20, 1660, 560, [(D["E_moi"], (0, 0, 0), 3), (D["E_volet"], (220, 60, 40), 1), (D["E_gauch"], (40, 90, 220), 1)], (-179, -6, -161, 1), za)
bloc(20, 610, 1000, 560, [(D["I_moi"], (0, 0, 0), 3), (D["I_volet"], (220, 60, 40), 1)], (-184, -26, -164, -15), za)
o = np.array(G.OUVERTURE_TRAIN); o = np.stack([o[:, 0], 0 * o[:, 0], o[:, 1]], 1); o = np.stack([o, np.roll(o, -1, 0)], 1)
bloc(20, 1190, 1660, 290, [(o, (0, 0, 0), 3), (D["col"], (220, 60, 40), 1), (D["support"], (40, 160, 60), 2), (D["porte"], (40, 90, 220), 1)], (-168, 76, -146, 83.5), xa)
im.save(O + "coupes.png")
c = D["col"]; m = c.mean(1)
for a0, a1 in ((-151, -148), (-163, -159)): k = (m[:, 2] > a0) & (m[:, 2] < a1); q = c[k].reshape(-1, 3); print("col", a0, a1, "x", q[:, 0].min(), q[:, 0].max(), "a", q[:, 2].min(), q[:, 2].max()); k2 = q[:, 0] > 78.6; print("  x>78.6 : a", q[k2, 2].min(), q[k2, 2].max())

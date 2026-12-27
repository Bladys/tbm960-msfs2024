import sys, os, math
sys.path.insert(0, sys.argv[1])
import numpy as np, cotes_aile as G
from PIL import Image, ImageDraw
out = sys.argv[2]
def dessine(x, f, a0=-158, a1=-197, W=1500):
    k = W / (a0 - a1); ys = [G.y_haut(x, a0), G.y_bas(x, a0)]; ym = max(ys) + 1.2; H = int(k * (ys[0] - ys[1] + 4)); im = Image.new("RGB", (W, H), "white"); D = ImageDraw.Draw(im); q = lambda a, y: (float((a0 - a) * k), float((ym - y) * k))
    a = np.linspace(a0, float(G.a_bf(x)) + .01, 300)
    for face, fy in (("h", G.y_haut), ("b", G.y_bas)):
        D.line([q(*p) for p in zip(a, fy(np.full(300, x), a))], fill=(170, 170, 170), width=1)
    al, ab = float(G.LEVRE(x)), float(G.LEVRE_B(x)); a = np.linspace(a0, al, 200); D.line([q(*p) for p in zip(a, G.y_haut(np.full(200, x), a))], fill=(0, 0, 0), width=3); a = np.linspace(a0, ab, 200); D.line([q(*p) for p in zip(a, G.y_bas(np.full(200, x), a))], fill=(0, 0, 0), width=3)
    S = G.section_volet(x); D.line([q(*p) for p in S] + [q(*S[0])], fill=(20, 60, 220), width=2)
    L = G.logement_volet(x); D.line([q(*p) for p in L], fill=(220, 30, 30), width=3)
    s = float(G.LONGERON_AR(x)); D.line([q(s, G.y_haut(x, s)), q(s, G.y_bas(x, s))], fill=(0, 150, 0), width=3)
    A = float(G.axe_volet(x)[2]); D.line([q(A, ym - .3), q(A, ym - 6)], fill=(230, 180, 0))
    D.text((8, 4), "x=%.1f levre a=%.2f levre_b=%.2f longeron=%.2f logement bas (%.2f,%.2f) haut (%.2f,%.2f)" % (x, al, ab, s, *L[0], *L[-1]), fill=(0, 0, 0)); im.save(f)
for x in (32.0, 40.0, 73.8, 113.0, 160.0, 196.0): dessine(x, os.path.join(out, "sec_%03d.png" % x))
np.set_printoptions(suppress=True, precision=2)
for n in G.PLANS: print(n, "extrados", np.round(G.x_bout(n, np.array([-165., -175, -185, -195]), "h"), 2), "intrados", np.round(G.x_bout(n, np.array([-165., -175, -185, -195]), "b"), 2))
R = G.RAIL_I; print("logement i", G.x_plan((G.RAIL_I, 76.0), -22, -175), "e", G.x_plan((G.RAIL_E, -76.0), -5, -172)); print("limite saumon", G.LIMITE_SAUMON[[0, 5, 30, 40, 60, -30, -1]])
print("a_ba, a_bf 29.62", G.a_ba(29.62), G.a_bf(29.62), "LEVRE", G.LEVRE(29.62), "LEVRE_B", G.LEVRE_B(29.62), "AILERON", G.AILERON_H(201), G.AILERON_B0(201), G.AILERON_B1(201), G.LEVRE(201), G.LEVRE_B(201), "longeron", G.LONGERON_AR(np.array([30, 100, 200, 239.])))

# -*- coding: utf-8 -*-
"""Dessine une forme de disjoncteur (ecrou, col, tete, collerette) sur 07a et 07b avec les cameras calees, et lit les filets."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures")
from cam07ab import *
from PIL import Image, ImageDraw
p = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/cam07ab.npy"); ca, cb, h, dn, il, U, V = unpack(p); IM = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/images/"; S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
def sur(c, z, pl=PL, n=0.0):
    """pixel -> (u, v) dans le plan pl a la hauteur n."""
    Rr = rod(c[3:6]); d = Rr.T @ np.array([(z[0] - 504) / c[6], (z[1] - 384) / c[6], 1.0]); o = c[:3]; a = np.array(pl.uv(o)[:3], float); b = np.array(pl.uv(o + d)[:3], float) - a; t = (n - a[2]) / b[2]; return (a + b * t)[:2]
if __name__ == "__main__":
    A = float(sys.argv[1]) if len(sys.argv) > 1 else 14.3; ze, rc, zc, rt, zt, rk, zk0, zk1 = 3.0, 5.5, 7.5, 3.9, h, 8.0, h - 4.6, h - .6
    def cercles(d, c, f0, Z, u, v, L):
        for r, z, col, six_ in L:
            t = np.radians(np.arange(0, 361, 60 if six_ else 10)); P_ = pt(u + r * np.cos(t), v + r * np.sin(t), z); q_ = (proj(c, P_) - f0) * Z; d.line([tuple(x) for x in q_], fill=col, width=1)
    for nom, f, c, boite, Z, L in (("a", "07a_disjoncteurs.jpg", ca, (585, 60, 795, 180), 8, [(7, 1), (8, 1), (9, 1), (9, 0), (8, 0)]), ("a2", "07a_disjoncteurs.jpg", ca, (500, 200, 740, 340), 7, [(5, 2), (6, 2), (5, 3), (6, 3), (7, 3), (8, 3)]), ("b", "07b_disjoncteurs_bloc_haut.jpg", cb, (400, 360, 610, 500), 8, [(6, 0), (7, 0), (8, 0), (9, 0)])):
        im = Image.open(IM + f).convert("RGB").crop(boite).resize(((boite[2] - boite[0]) * Z, (boite[3] - boite[1]) * Z), Image.BICUBIC); d = ImageDraw.Draw(im); f0 = np.array(boite[:2])
        for i, j in L:
            G = [(A / math.sqrt(3), 0, (255, 160, 0), 1), (A / math.sqrt(3), ze, (255, 220, 0), 1), (rc, ze, (0, 200, 255), 0), (rc, zc, (0, 200, 255), 0), (rt, zc, (0, 255, 90), 0), (rt, zt, (0, 255, 90), 0)]
            if (i, j) == (9, 0): G += [(rk, zk0, (255, 0, 255), 0), (rk, zk1, (255, 0, 255), 0)]
            if (i, j) == (5, 3): G = [(5.6, 0.5, (255, 0, 255), 0)]
            cercles(d, c, f0, Z, U[i], V[j], G)
        im.save(S + "forme_%s.png" % nom); print(nom, im.size)
    print("filets 07a :")
    for nom, L in dict(droite=[(1405, 100), (1372, 700)], rouge_r2=[(178, 127), (336, 177), (518, 224), (705, 277)], montant=[(765, 330), (753, 540)], rouge_r3=[(800, 590), (1000, 647), (1120, 682), (1320, 732)], vert_r4=[(320, 730), (450, 770), (1080, 950), (1300, 1010)], blanc_r1=[(930, 42), (1340, 145)]).items(): print("  ", nom, [np.round(sur(ca, qa(*z)), 1).tolist() for z in L])
    print("filets 07b :")
    for nom, L in dict(haut=[(200, 620), (500, 703), (800, 787)], droite=[(948, 850), (925, 1050)], blanc_r1=[(250, 880), (400, 920), (560, 965), (880, 1055)]).items(): print("  ", nom, [np.round(sur(cb, q(*z)), 1).tolist() for z in L])

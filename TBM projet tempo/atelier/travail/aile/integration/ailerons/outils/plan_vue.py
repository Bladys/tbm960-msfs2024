# coupes des pieces par une tranche horizontale du plan des tiges : vue dans un repere choisi. arguments : <aile> <npz> <sortie> <repere: tab|bielle_i|poussoir>
import sys, colorsys; sys.path[:0] = [sys.argv[1]]
import numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
from PIL import Image, ImageDraw, ImageFont
D = np.load(sys.argv[2]); noms = [str(n) for n in D["noms"]]; E = [str(e) for e in D["etats"]]; F = ImageFont.truetype("arial.ttf", 14)
def place(nom, j): m = D[nom + "|m"][j]; return D[nom + "|v"] @ m[:3, :3].T + m[:3, 3]
def segs(P, t, d):
    S = []
    for a, b, c in t[(np.sign(d[t]).min(1) < 0) & (np.sign(d[t]).max(1) > 0)]:
        q = [P[i] + (P[j] - P[i]) * d[i] / (d[i] - d[j]) for i, j in ((a, b), (b, c), (c, a)) if d[i] * d[j] < 0]
        if len(q) == 2: S.append(q)
    return S
def dessin(sortie, o, ux, uy, pieces, j, demi, titre, prof=0.0, W=900):
    ux, uy = np.asarray(ux, float), np.asarray(uy, float); n = np.cross(ux, uy); im = Image.new("RGB", (W, W), "white"); d = ImageDraw.Draw(im); k = W / (2 * demi); f = lambda q: ((q @ ux + demi) * k, (demi - q @ uy) * k); pas = .25 if demi < 2 else .5
    for v in np.arange(-demi, demi + .01, pas): d.line([(0, (demi - v) * k), (W, (demi - v) * k)], (235, 235, 235)); d.line([((v + demi) * k, 0), ((v + demi) * k, W)], (235, 235, 235))
    for i, nom in enumerate(pieces):
        P = place(nom, j) - o; c = tuple(int(255 * v) for v in colorsys.hsv_to_rgb((i * .618) % 1, .9, .65)); d.text((6, 22 + 16 * i), nom, c, F)
        for a, b in segs(P, D[nom + "|t"], P @ n - prof): d.line([f(a), f(b)], c, 2)
    d.text((6, 4), titre + " %s, plan a %.3f in" % (E[j], prof), (0, 0, 0), F); im.save(sortie)
if __name__ == "__main__":
    s = sys.argv[3]; R = K.REPERES
    # compensateur : plan qui contient la tige 1, perpendiculaire a l'axe du compensateur
    for j in (0, 7, 8, 9):
        ax = K.DIR_TAB; B = K.BOULONS[0]; v = np.array([0, 1.0, 0]); v = K.norme(v - (v @ ax) * ax); u = np.cross(v, ax); u = u if u[2] > 0 else -u
        m = D["TAB_BOULONS|m"][j]; o = B @ m[:3, :3].T + m[:3, 3]; ma = m[:3, :3]; dessin(s + "tab%d.png" % j, o, u, v, ["TAB_BIELLETTE_1", "TAB_CORPS", "TAB_GUIGNOL", "TAB_BOULONS", "AILERON_CARTER", "AILERON_CARTER_SEMELLE", "AILERON_CORPS_G", "AILERON_PASSAGE"], j, 1.6, "tige 1", .18)

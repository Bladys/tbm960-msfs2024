import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
import re; src = open("H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512/cale.py", encoding="utf-8").read()
src = src.replace('((6.399, .595, -4.473), (859, 364), 1.), ', '').replace('((2.46, .802, -9.095), (1650, 392), .5), ', '').replace('((.206, -.207, -8.299), (1388, 510), .6), ', '')
t0 = time.time(); exec(compile(src, "cale2", "exec"))
import pickle
S = [s for s in charge() if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]; print("charge", round(time.time() - t0, 1))
def cadre(p, r, f, nom, faux=False):
    """rend la zone r = (x0, y0, x1, y1) de la photo, agrandie f fois, par la camera calee p"""
    a, d, h = base(p); cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2; dx, dy = (cx - p[7]) / p[6], (p[8] - cy) / p[6]
    # camera inclinee vers le centre de la zone, puis reprojection exacte de la zone de la photo
    L, H = int((r[2] - r[0]) * f), int((r[3] - r[1]) * f); W2 = max(p[7] - r[0], r[2] - p[7]); H2 = max(p[8] - r[1], r[3] - p[8]); g = H2 / p[6]
    # tuile : on demande l'image entiere centree sur le point principal, a l'echelle f, puis on recadre
    LL, HH = int(round(2 * W2 * f)), int(round(2 * H2 * f)); K = camera(p[:3], a, d, g); K = K.astype(np.float32)
    im, Q, X = rend(S, K, LL, HH, None, faux=faux, soleil=(.62, .70, .36)); x0, y0 = int(round((r[0] - p[7] + W2) * f)), int(round((r[1] - p[8] + H2) * f)); im = im.crop((x0, y0, x0 + L, y0 + H)); im.save(ICI + nom); return im, Q[y0:y0 + H, x0:x0 + L]
if __name__ == "__main__":
    im, Q = cadre(p, (0, 0, 2000, 879), 1., "n1_vue.png"); print("rendu", round(time.time() - t0, 1)); a = Image.open(ICI + "user_1.png"); o = Image.new("RGB", (2000, 879 * 2)); o.paste(a, (0, 0)); o.paste(im, (0, 879)); o.save(ICI + "n1_deux.png")

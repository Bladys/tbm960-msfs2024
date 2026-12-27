"""reporte.py courbes.json camera(c980|c330|chls|cho|cdh) x0,y0,x1,y1 agrandissement sortie.jpg motif=couleur [motif=couleur ...] [gamma=.8]
Courbes H (porte fermee) reportees sur une photo calee. Motif : debut du nom de la courbe."""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageOps
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; D = T + "fuselage/recherche/portes/"; Z = T + "fuselage/recherche/photos/vues/"; O = T + "fuselage/travail/porte_pilote/outils/"
PH = dict(c980=D + "t980_pilote_z.jpg", c330=D + "n330kt_ml_pil.jpg", cho=Z + "hahf_pilote.png", cdh=Z + "n960dh_pilote.png")
C = json.load(open(sys.argv[1])); cam = sys.argv[2]; b = [float(v) for v in sys.argv[3].split(",")]; k = float(sys.argv[4]); z = np.load(O + cam + ".npz"); R, o = z["R"], z["pos"]; f, cx, cy = (float(z[n]) for n in ("f", "cx", "cy"))
im = Image.open(PH[cam]).convert("RGB").crop(tuple(int(v) for v in b)); im = ImageOps.autocontrast(im.resize((int((b[2] - b[0]) * k), int((b[3] - b[1]) * k)), 3), cutoff=(1, 4)); nu = im.copy(); d = ImageDraw.Draw(im)
for a in sys.argv[6:]:
    m, c = a.split("="); 
    for n, P in C.items():
        if n.startswith(m): X = (np.array(P) - o) @ R.T; p = np.stack([(cx + f * X[:, 0] / X[:, 2] - b[0]) * k, (cy + f * X[:, 1] / X[:, 2] - b[1]) * k], 1); d.line([tuple(v) for v in p], fill=c, width=2)
r = Image.new("RGB", (2 * im.width + 6, im.height), "red"); r.paste(nu, (0, 0)); r.paste(im, (im.width + 6, 0)); r.save(sys.argv[5], quality=93); print(r.size)

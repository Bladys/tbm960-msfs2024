# intc.py nom=x0,y0,w,h:W ... : cadres de la photo interieure (1989 x 930) -> cadres.json et p_<nom>.png
import sys, json, numpy as np
from scipy.spatial.transform import Rotation as Rot
w, h = 1989, 930; c = np.load("cam_w3_sw3.npy")
from PIL import Image
V = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; J = []; f = float(np.exp(c[6]) * 1000); R = Rot.from_rotvec(c[:3]).as_matrix(); G = 1.0
im0 = Image.open(V + "recherche/portes/cj_petit.jpg").convert("RGB")
for a in sys.argv[1:]:
    if a.startswith("gamma="): G = float(a[6:]); continue
    n, r = a.split("=", 1); r = r.split(":"); x0, y0, l, m = [float(v) for v in r[0].split(",")]; Wd = int(r[1]); J.append(dict(nom=n, etat="", cadre=[x0, y0, l, m], W=Wd, f=f, cx=w / 2 + c[7], cy=h / 2 + c[8], R=R.tolist(), pos=[float(v) for v in c[3:6]], centre=[21.0, 6.0, -212.0], large=45.0))
    im = im0.crop((int(x0), int(y0), int(x0 + l), int(y0 + m))).resize((Wd, int(round(Wd * m / l))), Image.LANCZOS)
    if G != 1: im = im.point([int(255 * (i / 255) ** (1 / G)) for i in range(256)] * 3)
    im.save(V + "travail/porte_cabine/vues/p_%s.png" % n)
json.dump(J, open(V + "travail/porte_cabine/cadres.json", "w")); print(len(J), "cadres ; camera", np.round(c[3:6], 1), "f %.0f" % f)

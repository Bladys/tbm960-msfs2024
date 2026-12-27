"""Pose la bande haute (forme basse) sur F-HAHF et F-WWRJ pour controle."""
import runpy, numpy as np, io, contextlib, sys
MD = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/"; sys.path.insert(0, MD); b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("verif.py", run_name="__main__"); H = runpy.run_path(MD + "haf2.py", run_name="h")
for l in b.getvalue().splitlines():
    if l.startswith("traverse"): print(l)
with contextlib.redirect_stdout(b): G = runpy.run_path(MD + "wwg.py", run_name="g")
import disj as DJ
from PIL import Image, ImageDraw
S = Q["S"]; C = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/brouillon/c/"; OUT = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
qh, qw = np.load(MD + "haf3.npy"), np.load(MD + "wwg.npy")
def dessine(img, boite, k, vers, f, gain):
    im = Image.open(C + img).convert("RGB").crop(boite); im = im.resize((im.width * k, im.height * k), Image.LANCZOS); a = np.clip(np.asarray(im) / 255 * gain, 0, 1) ** .75; im = Image.fromarray((a * 255).astype(np.uint8)); net = im.copy(); D = ImageDraw.Draw(im)
    for n, col in (("DIS_002_FIXE", (0, 220, 255)), ("DIS_001", (120, 255, 120)), ("DIS_002", (255, 255, 0)), ("DIS_003", (0, 255, 120)), ("DIS_004", (0, 255, 120)), ("DIS_005", (0, 255, 120)), ("DIS_006", (0, 255, 120))):
        V, T = S[n]; P_ = V / 25.4 - np.array(DJ.BN.o); uvn = np.c_[P_ @ DJ.BN.u, P_ @ DJ.BN.v, P_ @ DJ.BN.n] * 25.4; X = np.array([H["bp"](*q) for q in uvn]); Z = (vers(X) - np.array(boite[:2])) * k; ed = {}
        for t in T:
            nn = np.cross(uvn[t[1]] - uvn[t[0]], uvn[t[2]] - uvn[t[0]]); nn /= np.linalg.norm(nn) + 1e-9
            for i in range(3): ed.setdefault(tuple(sorted((int(t[i]), int(t[(i + 1) % 3])))), []).append(nn)
        for e, ns in ed.items():
            if len(ns) < 2 or ns[0] @ ns[1] < .8: D.line([tuple(Z[e[0]]), tuple(Z[e[1]])], fill=col, width=1)
    for a, z in (((DJ.XB(-16.1), -16.1), (101.5, -16.1)), ((DJ.XB(16.4), 16.4), (101.5, 16.4)), ((DJ.XB(-16.1), -16.1), (DJ.XB(16.4), 16.4)), ((-56.5, -15.5), (-56.5, 15.8)), ((42.8, -15), (42.8, 9.4)), ((101.5, -16.1), (101.5, 16.4))):
        p = (vers(np.array([H["bp"](*a, 0), H["bp"](*z, 0)])) - np.array(boite[:2])) * k; D.line([tuple(p[0]), tuple(p[1])], fill=(255, 90, 255), width=1)
    w = Image.new("RGB", (im.width, im.height * 2)); w.paste(net, (0, 0)); w.paste(im, (0, im.height)); w.save(OUT + f); print(f, w.size)
dessine("disj_haf.jpg", (20, 230, 300, 400), 6, lambda X: H["cam2"](qh, X), "sur_haf.png", 1.5)
dessine("disj_ww.jpg", (230, 0, 560, 190), 5, lambda X: G["Y"](qw, X), "sur_ww.png", 1.4)

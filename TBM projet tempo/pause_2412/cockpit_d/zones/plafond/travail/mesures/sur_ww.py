"""Pose la garde d'ESS BUS TIE (forme basse) sur la photo de F-WWRJ, avec les deux cameras retenues."""
import runpy, numpy as np, io, contextlib, sys
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures")
b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("verif.py", run_name="__main__")
import disj as DJ, math
with contextlib.redirect_stdout(b): import tie as TI
from PIL import Image, ImageDraw
S = Q["S"]; DU = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].lstrip("-").replace(".", "").isdigit() else 0.0
im = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/brouillon/c/disj_ww.jpg").convert("RGB")
o = np.array(TI.z1(0, 0), float); print("z1(0,0) =", o, " z1(100,0) =", TI.z1(100, 0))
OUT = []
for F in (2000, 3300):
    w = np.load(TI.W + "wwf_%d.npy" % F); x0, y0, x1, y1 = o[0] - 40, o[1] - 60, o[0] + 330, o[1] + 220; k = 5; c = im.crop(tuple(int(v) for v in (x0, y0, x1, y1))).resize((int(x1 - x0) * k, int(y1 - y0) * k), 3); a = np.clip(np.asarray(c) / 255 * 1.8, 0, 1) ** .6; c = Image.fromarray((a * 255).astype(np.uint8)); D = ImageDraw.Draw(c)
    for n, col in (("DIS_002_FIXE", (0, 220, 255)), ("DIS_002", (255, 255, 0)), ("DIS_003", (0, 255, 120)), ("DIS_003_FIXE", (255, 120, 255)), ("DIS_004", (0, 255, 120)), ("DIS_004_FIXE", (255, 120, 255))):
        V, T = S[n]; pl = [DJ.BN.uv(p / 25.4) if False else None for p in V[:0]]; uvn = np.array([[(p / 25.4 - DJ.BN.o) @ DJ.BN.u * 25.4, (p / 25.4 - DJ.BN.o) @ DJ.BN.v * 25.4, (p / 25.4 - DJ.BN.o) @ DJ.BN.n * 25.4] for p in V]); P_ = np.array([TI.cam(w, TI.bp(*q))[0] for q in uvn]) - (int(x0), int(y0)); P_ *= k; ed = {}
        for t in T:
            nn = np.cross(uvn[t[1]] - uvn[t[0]], uvn[t[2]] - uvn[t[0]]); nn /= np.linalg.norm(nn) + 1e-9
            for i in range(3): e = tuple(sorted((int(t[i]), int(t[(i + 1) % 3])))); ed.setdefault(e, []).append(nn)
        q = {}
        for e, ns in ed.items():
            if len(ns) < 2 or ns[0] @ ns[1] < .9: D.line([tuple(P_[e[0]]), tuple(P_[e[1]])], fill=col, width=1)
    c.save("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/sur_ww_%d.png" % F); print(F, c.size)

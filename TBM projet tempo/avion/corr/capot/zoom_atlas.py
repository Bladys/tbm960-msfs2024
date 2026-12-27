# morceaux de l'atlas : bord avant roule et ouies du ventre, avant et apres
import numpy as np
from PIL import Image
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"; C = D + "corr/capot/"
for k, f in (("avant", C + "avant/TBM960_CAPOT_ALBD.png"), ("apres", D + "projet/texture/TBM960_CAPOT_ALBD.png")):
    d = np.load(C + "k_%s.npz" % k); u, p, o, noms, m = d["u"], d["p"], d["o"], list(d["noms"]), d["m"]; im = Image.open(f).convert("RGB"); W = im.size[0]
    q = u[(o == noms.index("OUIES_VENTRE"))]; q = q.reshape(-1, 2) * W; x0, y0 = q.min(0); x1, y1 = q.max(0); print(k, "ouies", (x0, y0, x1, y1))
    r = (m == "capot_ext") & np.isin(np.array(noms)[o], ("CAPOT_AV_SUP", "CAPOT_AV_INF")) & (p[..., 2].min(1) > -5.0) & (u[..., 1].max(1) < .5); q = u[r].reshape(-1, 2) * W; print(k, "bord", q.min(0).round(), q.max(0).round())

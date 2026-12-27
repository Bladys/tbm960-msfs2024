import sys, time, json; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche")
from ras import *
S = Scene(); t = time.time()
for v in json.loads(open(T + sys.argv[1] + ".json", encoding="utf-8").read()):
    d = v["dir"]; h = v.get("haut", (0, 1, 0) if abs(d[1]) < .9 * np.linalg.norm(d) else (1, 0, 0))
    r = vue(S, v["c"], d, v["l"], v.get("px", 1600), v.get("ratio", .62), haut=h, livree=v.get("livree", "texture"), sauf=v.get("sauf", ()), eclaire=v.get("ecl", True)); sauve(r["vu"], v["n"]); print(v["n"], "%.0f s" % (time.time() - t), flush=True)
    for q in v.get("quoi", []):
        x, y = q; ti = r["ti"][y, x]
        if ti < 0: print("   ", q, "vide"); continue
        p = r["c"] + (x + .5 - r["W"] / 2) / r["e"] * r["x"] + (r["H"] / 2 - y - .5) / r["e"] * r["y"] + r["z"][y, x] * r["zc"]
        print("   ", q, S.noms[S.pid[ti]], S.tex[S.mat[ti]][6], "pos %.2f %.2f %.2f" % tuple(p), "albd", r["alb"][y, x].astype(int), "orm", r["orm"][y, x].astype(int), "n", np.round(r["n"][y, x], 2), flush=True)

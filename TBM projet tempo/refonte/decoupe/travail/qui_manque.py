import sys, os, re, json
D = "refonte/decoupe/compare_decoupe.py"; src = open(D, encoding="utf-8").read(); N = sys.argv[1] if len(sys.argv) > 1 else "refonte/decoupe/projet/model"; sys.argv = [D, "refonte/avion/reference_model", N]
g = {"__file__": os.path.abspath(D), "__name__": "x"}; exec(compile(src[:src.index("TAB = []")], D, "exec"), g)
import numpy as np, reduction as RD
M = g["Modele"]; DC = g["DC"]; a = M("refonte/avion/reference_model/TBM960_FUSELAGE_LOD0.gltf"); B = [M(N + "/%s_LOD0.gltf" % m) for m in DC.MODELES]; sa, sb = g["soupe"]([a]), g["soupe"](B); r, t, im, Aa, Ab = g["un_a_un"](sa, sb)
nb = np.cross(sb[0][:, 1] - sb[0][:, 0], sb[0][:, 2] - sb[0][:, 0]); nb /= np.maximum(np.linalg.norm(nb, axis=1, keepdims=True), 1e-15); i = np.nonzero(~t & (Ab > 1e-9))[0]
for x in i:
    w = sa[3] == sb[3][x]; p = np.array([(j, k, 8 - j - k) for j in range(9) for k in range(9 - j)], float) / 8; P = p @ sb[0][x]; _, _, d = RD.proches(sa[0][w], np.zeros(w.sum(), int), P, np.repeat(nb[x][None], len(P), 0), None, 5); print(sb[3][x], "aire %.1f mm2" % (Ab[x] * 1e6), "ecart au plus %.4f mm a la surface de l'ancien noeud" % (d.max() * 1000))
avec = {x["name"] for b in B for x in b.j["materials"] if '"index"' in json.dumps(x)}; w = np.nonzero(t & (im > 1e-4) & np.isin(sb[2], list(avec)))[0]; print("images differentes", len(w))
for c, n in sorted(zip(*np.unique([sb[3][x] + " " + sb[2][x] for x in w], return_counts=True)), key=lambda x: -x[1])[:12]: print("  ", n, c)
o = w[np.argsort(-im[w])][:6]
for x in o: print(sb[3][x], sb[2][x], im[x], sb[1][x].round(3).tolist(), "aire", Ab[x] * 1e6)
print("--- planche")
for qui, S, A_ in (("ancien", sa, Aa), ("nouveau", sb, Ab)):
    for z in (-2.855, -2.866):
        w = np.nonzero((S[3] == "CABINE_MESH") & (np.abs(S[0][:, :, 2] - z).max(1) < 2e-3) & (S[0][:, :, 0].min(1) > -.41) & (S[0][:, :, 0].max(1) < -.16) & (S[0][:, :, 1].min(1) > .45) & (S[0][:, :, 1].max(1) < .53))[0]; print(qui, z, len(w), "aire", A_[w].sum() * 1e6)
        for x in w[:8]: print("    ", S[0][x].round(4).tolist())

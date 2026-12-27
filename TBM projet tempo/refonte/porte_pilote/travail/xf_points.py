# points H de l'encadrement, pour caler la photo n330kt_XF
import sys, os, json
sys.dont_write_bytecode = True
SF = sys.argv[sys.argv.index("--") + 1]; sys.path[:0] = [SF, os.path.dirname(SF)]
import numpy as np, pieces_fus_porte_pilote as M, mouv_fus_porte_pilote as MV
R = {}; tra, rot = M.tra, M.rot
for n, s in zip(("PP_PENE_HAUT", "PP_PENE_AV"), M.S_RECEPT):
    v = MV.PENES[n]; m = M.rep_chant(s, -1.92, .10) @ M.RX; t = np.linalg.inv(m) @ M.rep_pene(n) @ [v["bout"][0], v["y"], v["bout"][1], 1]; xt = float(t[0]); yt = float(t[1]); A = tra(0, -.46, .185) @ rot("X", -21.0)
    for k, q in (("a", tra(-.66, -.93, .185 + .1)), ("b", tra(.66, -.93, .185 + .1)), ("c", A @ tra(-.69, .33, .1)), ("d", A @ tra(.69, .33, .1))): R["%s_%s" % (n, k)] = (m @ tra(xt, 0, 0) @ q @ [0, 0, 0, 1])[:3].tolist()
    R[n + "_bout"] = (m @ [xt, yt + .42, .14, 1])[:3].tolist()
for i, c in enumerate(M.S_CH):
    for k, ds in (("h", -.535), ("b", .535)):
        q, w, _ = M.au(np.array([c + ds])); R["charn%d_%s_int" % (i, k)] = M.K.point(q + .03 * w, np.array([-.72]))[0].tolist(); R["charn%d_%s_ext" % (i, k)] = M.K.point(q, np.array([0.0]))[0].tolist()
s = np.arange(84.0, 121.01, .5); q, w, _ = M.au(s); h = M.habit(s); C = dict(s=s.tolist())
for nom, e, d in (("peau", 0, 0), ("mur", 0, -.6), ("mur2", 0, -1.2)): C[nom] = M.K.point(q + e * w, np.full(len(s), d)).tolist()
for k in range(10): C["hab%d" % k] = M.K.point(q + h[:, k, 0][:, None] * w, h[:, k, 1]).tolist()
W = M.K.point(q + 1.0 * w, np.full(len(s), -2.0)) - M.K.point(q, np.full(len(s), -2.0)); C["W"] = W.tolist(); N = M.K.point(q, np.full(len(s), -2.0)) - M.K.point(q, np.full(len(s), -3.0)); C["N"] = N.tolist()
R["cordon"] = MV.CORDON[0].tolist(); R["S_CORDON"] = M.S_CORDON; R["S_CH"] = M.S_CH; R["S_RECEPT"] = list(M.S_RECEPT)
json.dump(dict(points=R, courbes=C), open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/xf_points.json", "w")); print({k: np.round(v, 2).tolist() for k, v in R.items()})

# courbes du montant arriere (H, porte fermee) pour les reporter sur les photos calees ; attaches du cordon et de la bielle basse
import sys, os, json
sys.dont_write_bytecode = True
SF = sys.argv[sys.argv.index("--") + 1]; sys.path[:0] = [SF, os.path.dirname(SF)]
import numpy as np, pieces_fus_porte_pilote as M
import cotes_fuselage as F, mouv_fus_porte_pilote as MV
s = np.arange(36.0, 66.01, .5); q, w, _ = M.au(s); C = {}; n = len(s)
def li(e, d): return M.K.point(q + np.broadcast_to(np.asarray(e, float), (n,))[:, None] * w, np.broadcast_to(np.asarray(d, float), (n,))).tolist()
C["peau e0"] = li(0, 0)
r0 = M.REL(np.array(li(-1.2, -1.5))); eb, p, db, D = r0[5], r0[7], r0[11], r0[10]
ch = lambda d: eb - p * (db - d)
for d in (-1.0, -1.5, -2.0, -2.5): C["chant d%.1f" % d] = li(ch(d), d)
for d in (-2.6, -2.7, -2.8, -2.9, -3.0, -3.1): C["crete d%.1f" % d] = li(ch(d), d); C["face d%.1f +.3" % d] = li(ch(d) - .3, d); C["face d%.1f +.55" % d] = li(ch(d) - .55, d)
C["crete actuelle"] = li(ch(D), D)
R = M.trous_(); m = np.asarray(M._REP["PP_PENE_AR"], float)
for nom, (l, h, x0, y0) in {"fente act": (2.30, .92, 0, 0)}.items(): C[nom] = [(m @ [x + x0, y + y0, .0, 1])[:3].tolist() for x, y in ((-l / 2, -h / 2), (l / 2, -h / 2), (l / 2, h / 2), (-l / 2, h / 2), (-l / 2, -h / 2))]
C["rep x"] = [(m @ [0, 0, 0, 1])[:3].tolist(), (m @ [.5, 0, 0, 1])[:3].tolist()]; C["rep y"] = [(m @ [0, 0, 0, 1])[:3].tolist(), (m @ [0, .5, 0, 1])[:3].tolist()]
for i, nom in enumerate(("ar", "av", "haut")): v = R["voyants"][i]; C["voyant " + nom] = [(v @ [.2 * np.cos(t), .2 * np.sin(t), 0, 1])[:3].tolist() for t in np.linspace(0, 2 * np.pi, 25)]
print("s   e_chant(-1,-2,-3)  pente  D"); [print("%.1f %s %.2f %.2f" % (s[i], [round(float(ch(d)[i]), 2) for d in (-1, -2, -3)], p[i], D[i])) for i in range(0, n, 2)]
r = M.REL((m[:3, 3])[None])[:, 0]; print("centre fente : prof %.2f e %.2f  s %.2f" % (r[2], r[3], M.abs_ex(m[:3, 3])))
for ss in (44, 48, 52, 54, 56, 58): h = M.habit(np.array([float(ss)]))[0]; print("cadre s", ss, np.round(h, 2).tolist())
print("crete FACE_S :", [f for f in M.FACE_S if 33 < f[0] < 66])
# montant avant du cadre : section de l'habillage au droit de la platine et de l'anneau
for y in (2.35, 1.76, 1.31, -2.05, -3.0, -4.2): ss = M.s_y(y, False); h = M.habit(np.array([ss]))[0]; print("montant avant y %.2f s %.2f" % (y, ss), np.round(h[:8], 2).tolist())
for nom, a in (("platine", M.rep_chant(M.S_CORDON, -1.96, -.004)), ("anneau", M.sur_cadre(M.s_y(2.35, False), -2.90)), ("boitier", M.sur_cadre(M.s_y(-2.05, False), -2.42))): print(nom, np.round(np.asarray(a)[:3, 3], 3), "z", np.round(np.asarray(a)[:3, 2], 2), "x", np.round(np.asarray(a)[:3, 0], 2))
print("axe porte", [np.round(np.asarray(v, float), 3).tolist() for v in F.AXES["PORTE_PILOTE"]])
json.dump(C, open(os.environ["SORTIE_AR"] if "SORTIE_AR" in os.environ else "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/ar_courbes.json", "w"))
# points de la photo N330KT : camera calee sur la porte fermee -> dans le repere fixe, porte ouverte (etat 1)
z = np.load("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/outils/cameras/c330.npz"); P1 = np.asarray(F.matrice(*F.AXES["PORTE_PILOTE"]), float); Rf = z["R"] @ P1[:3, :3].T; of = P1[:3, :3] @ z["pos"] + P1[:3, 3]; f, cx, cy = (float(z[k]) for k in ("f", "cx", "cy"))
def px(P): X = (np.atleast_2d(P) - of) @ Rf.T; return np.stack([cx + f * X[:, 0] / X[:, 2], cy + f * X[:, 1] / X[:, 2]], 1), f / X[:, 2]
for nom, P in (("platine", M.rep_chant(M.S_CORDON, -1.96, -.004)[:3, 3]), ("anneau", M.sur_cadre(M.s_y(2.35, False), -2.90)[:3, 3]), ("boitier", M.sur_cadre(M.s_y(-2.05, False), -2.42)[:3, 3])): print("photo 330", nom, np.round(px(P)[0], 1).tolist(), "echelle", np.round(px(P)[1], 1).tolist())
for y in (-2.4, -3.0, -3.6, -4.2, -4.8):
    for d in (-1.9, -2.4, -2.9): P = M.sur_cadre(M.s_y(y, False), d)[:3, 3]; print("cadre y %.1f d %.1f" % (y, d), np.round(P, 2).tolist(), "-> photo", np.round(px(P)[0][0], 1).tolist())
# bout de la bielle cote porte : rayon de la photo (porte fermee) jusqu'au chant (garniture basse) et jusqu'a l'aile du caisson
o = z["pos"]
for u, v in ((610, 1147), (600, 1148), (585, 1150), (570, 893)):
    d = np.array([(u - cx) / f, (v - cy) / f, 1.0]) @ z["R"]; d /= np.linalg.norm(d); t = np.arange(20, 170, .02); Q = o + t[:, None] * d; ok = (Q[:, 2] > -122) & (Q[:, 2] < -112) & (Q[:, 0] > 17) & (Q[:, 0] < 27); g = np.full(len(t), 9.0); g[ok] = M.f_bas(Q[ok], 1); k = np.nonzero(g <= 0)[0]
    r = M.REL(Q[ok]); j = np.nonzero((r[3] > -2.4) & (r[2] > -3.2) & (r[2] < 0))[0]
    print("pixel", (u, v), "garniture", (np.round(Q[k[0]], 2).tolist(), np.round(M.REL(Q[k[0]][None])[2:4, 0], 2).tolist()) if len(k) else None, "rayon (d, e) :", [(np.round(Q[ok][i], 2).tolist(), round(float(r[2, i]), 2), round(float(r[3, i]), 2)) for i in j[::25]][:9])

# points du cadre pour caler n330kt_XF, coupe du montant avant pour la tige basse, controle du doigt dans la fente arriere
import sys, os, json
sys.dont_write_bytecode = True
src = open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/xf_points.py", encoding="utf8").read(); exec(src)
import cotes_fuselage as F
P1 = F.matrice(*F.AXES["PORTE_PILOTE"]); g = M.rep_pene("PP_PENE_AR"); v = MV.PENES["PP_PENE_AR"]; T_ = M.trous_(); f = np.linalg.inv(T_["PP_PENE_AR"]) @ g
print("fente ar", np.round(T_["PP_PENE_AR"], 3).tolist())
for k in ("pivot", "coude", "bout"): print(k, np.round(f @ [v[k][0], v["y"], v[k][1], 1], 3)[:3])
for k, m in zip(("ar", "av", "haut"), T_["voyants"]): print("voyant", k, np.round(m[:3, 3], 2), np.round(m[:3, 2], 2))
for y in (-3.5, -4.1):
    s = M.s_y(y, False); q, w, _ = M.au(np.array([s])); print("y", y, "s", s, "habit", np.round(M.habit(np.array([s]))[0], 2).tolist())
    for e, d in ((0, 0), (-.11, -.1), (-.11, -1.23), (-.11, -1.7), (-.2, -2.65)): print("   cadre e d", e, d, np.round(M.K.point(q + e * w, np.array([float(d)]))[0], 3))
    for d in (-1.2, -1.6, -2.0, -2.4, -2.8, -3.2):
        m = M.sur_porte(M.f_bas, s, d); print("   porte d", d, np.round(m[:3, 3], 3), "Z", np.round(m[:3, 2], 2), "ouverte", np.round((P1 @ [*(m[:3, 3] - .3 * m[:3, 2]), 1])[:3], 2))
m = M.sur_cadre(M.s_y(-4.1, False), -2.65); print("cadre M", np.round(m, 3).tolist())

# flexible, amortisseur detendu, sur la vue interieure de D-FBNV : ancien (13,1 in) et nouveau (12,0 in)
import ch, numpy as np, importlib.util, dess, mouv_aile_jambe as MV, cotes_aile as G
import cams as CA
np.set_printoptions(precision=2, suppress=True, linewidth=200); c = CA.C["dt2"]; Z = np.load(ch.U + "ref/famille.npz")
def px(P): q = (CA.dessin(P, 1) - c["p"]) @ c["R"].T; return np.stack([c["W"] / 2 + c["F"] * q[:, 0] / q[:, 2], c["H"] / 2 - c["F"] * q[:, 1] / q[:, 2]], 1)
PH = np.array([(483, 365), (484, 440), (486, 500), (488, 530), (490, 570), (478, 610), (462, 650), (447, 690), (438, 730), (432, 775)], float) * 1.06 / 4.5 + np.array([2203, 1769])
A = px(np.array([[76.26, -30, -157], [76.26, -40, -157.0]])); k = np.linalg.norm(A[1] - A[0]) / 10; print("echelle %.2f px/in" % k)
sp = importlib.util.spec_from_file_location("vm", ch.U + "src/mouv_aile_jambe.py"); V = importlib.util.module_from_spec(sp); sp.loader.exec_module(V)
def ecart(L): a, b = L[:-1], L[1:]; e = b - a; t = np.clip(((PH[:, None] - a) * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-9), 0, 1); return np.linalg.norm(PH[:, None] - a - t[..., None] * e, axis=2).min(1) / k
for nom, P in (("ancien", V.courbe(0.0)), ("nouveau", Z["Q"][0])): x = ecart(px(P + V.BASE)); print(nom, "ecart en in", x, "moyen %.2f max %.2f" % (x.mean(), x.max()))
for nom, P in (("H0", G.COMPAS_H0), ("S0", G.COMPAS_S0), ("B0", G.COMPAS_B0), ("collier", V.PINCE + V.BASE), ("depart", V.DEPART + V.BASE)): q = (px(np.array([P]))[0] - np.array([2203, 1769])) * 4.5 / 1.06; print(nom, "attendu dans la vue agrandie", q)

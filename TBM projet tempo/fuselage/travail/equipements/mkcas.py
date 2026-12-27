# mkcas.py : pour catrendu.py et catplanche.py, camera locale (distorsion comprise au premier ordre) et cadre autour du marker sur les photos d'avion calees -> mk_cas.json
import json; from mesure import *; from scipy.spatial.transform import Rotation as Rot
Z = np.load("eq_mesh.npz"); V = Z["EQ_MARKER|V"].astype(float); R = {}
for ph in ("hf22", "n961pg", "n4md", "fbnv"):
    c = CAM[ph]; m = (V.min(0) + V.max(0)) / 2; K = np.array(c["R"]); p = np.array(c["pos"]); X = K @ (m - p); u = X[:2] / X[2]; r2 = float(u @ u); f = c["f"] * (1 + 2 * c["k1"] * r2); t = cam(ph, m[None])[0][0]; C = t - f * u; uv = cam(ph, V)[0]; b = [int(uv[:, 0].min() - 10), int(uv[:, 1].min() - 12), int(uv[:, 0].max() + 12), int(uv[:, 1].max() + 14)]
    R[ph] = dict(q=[float(f)] + Rot.from_matrix(K).as_rotvec().tolist() + (-K @ p).tolist(), C=[float(C[0] - b[0]), float(C[1] - b[1])], b=b, v=m.tolist(), f=FIC[ph])
for cle, ph, ob in (("gr_nx", "nx", "EQ_GRILLE"), ("gr_kj", "kj", "EQ_GRILLE")):
    c = CAM[ph]; W_ = Z[ob + "|V"].astype(float); m = (W_.min(0) + W_.max(0)) / 2; K = np.array(c["R"]); p = np.array(c["pos"]); X = K @ (m - p); u = X[:2] / X[2]; r2 = float(u @ u); f = c["f"] * (1 + 2 * c["k1"] * r2); t = cam(ph, m[None])[0][0]; C = t - f * u; uv = cam(ph, W_)[0]; b = [int(uv[:, 0].min() - 14), int(uv[:, 1].min() - 14), int(uv[:, 0].max() + 14), int(uv[:, 1].max() + 14)]
    R[cle] = dict(q=[float(f)] + Rot.from_matrix(K).as_rotvec().tolist() + (-K @ p).tolist(), C=[float(C[0] - b[0]), float(C[1] - b[1])], b=b, v=m.tolist(), f=FIC[ph])
TR = ["EQ_TRAPPE_ELT", "EQ_TRAPPE_FEUILLURE", "EQ_LOQUET_AR", "EQ_LOQUET_AV", "EQ_LOQUET_FOND", "ETIQUETTE_ELT_ICI", "PEAU_AR_D", "PEAU_AR_V"]; SG = ["EQ_STATIQUE_G", "ETIQUETTE_KEEP_CLEAN_G", "PEAU_AR_G", "PEAU_AR_V"]; SD = ["EQ_STATIQUE_D", "ETIQUETTE_KEEP_CLEAN_D", "PEAU_AR_D", "PEAU_AR_V"]; PG = ["EQ_PLAQUE_CONSTRUCTEUR", "EQ_PLAQUES_RIVETS", "ETIQUETTE_PLAQUE_CONSTRUCTEUR", "PEAU_AR_G", "PEAU_AR_V"]
CO = ["EQ_COM2_LAME", "EQ_COM2_TUBE", "EQ_VIS_TOIT", "EQ_JOINTS_TOIT", "PEAU_MI_G", "PEAU_MI_D"]; BA = ["EQ_ELT_ANTENNE", "EQ_VIS_TOIT", "EQ_JOINTS_TOIT", "PEAU_AR_D", "PEAU_AR_G"]
# cle, photo, objet cadre, marge (pixels), objets rendus, agrandissement
PLUS = [("tr_nx", "nx", "EQ_TRAPPE_ELT", 12, TR, 4), ("tr_kj", "kj", "EQ_TRAPPE_ELT", 8, TR, 8), ("tr_hf22", "hf22", "EQ_TRAPPE_ELT", 6, TR, 10), ("tr_n961pg", "n961pg", "EQ_TRAPPE_ELT", 6, TR, 10), ("st_nx", "nx", "EQ_STATIQUE_D", 40, SD, 6), ("st_nxg", "nxg", "EQ_STATIQUE_G", 24, SG, 8), ("pq_nxg", "nxg", "EQ_PLAQUE_CONSTRUCTEUR", 16, PG, 8), ("co_nx", "nx", "EQ_COM2_LAME", 30, CO, 2), ("ba_nx", "nx", "EQ_ELT_ANTENNE", 20, BA, 3)]
for cle, ph, ob, mg, noms, e in PLUS:
    c = CAM[ph]; W_ = Z[ob + "|V"].astype(float); m = (W_.min(0) + W_.max(0)) / 2; K = np.array(c["R"]); p = np.array(c["pos"]); X = K @ (m - p); u = X[:2] / X[2]; r2 = float(u @ u); f = c["f"] * (1 + 2 * c["k1"] * r2); t = cam(ph, m[None])[0][0]; C = t - f * u; uv = cam(ph, W_)[0]; b = [int(uv[:, 0].min() - mg), int(uv[:, 1].min() - mg), int(uv[:, 0].max() + mg), int(uv[:, 1].max() + mg)]
    R[cle] = dict(q=[float(f)] + Rot.from_matrix(K).as_rotvec().tolist() + (-K @ p).tolist(), C=[float(C[0] - b[0]), float(C[1] - b[1])], b=b, v=m.tolist(), f=FIC[ph], noms=noms, e=e)
json.dump(R, open("mk_cas.json", "w")); print({k: v["b"] for k, v in R.items()})

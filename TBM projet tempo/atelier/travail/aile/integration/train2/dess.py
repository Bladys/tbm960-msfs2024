# rendu logiciel avec les cameras « dessin » (bn, dt2, ekz, cad, sir2) : contour du modele pose sur la photo
import rast as R, ch, sys, numpy as np
sys.path[:0] = [ch.W + "travail/aile/puits/ref"]
import cams as CA
R.Image.MAX_IMAGE_PIXELS = None
PH = dict(dt2=ch.R + "train_puits/images/DFBNV_TBM940_droite_dessous_2025-09.jpg", bn=ch.R + "ailerons/TBM850_N850BN_2014_dessous_original_3764.jpg", ekz=ch.R + "train_puits/images/OEEKZ_TBM960_train_rentre_2025-01.jpg", sir2=ch.R + "train_puits/images/officiel_TBM960_Sirocco_dessous_avant_1920.jpg", cad=ch.R + "train_puits/images/verin_pdf_p1_0.jpeg")
def fais(n, etat, boite, k, cote, sortie, sans=(), gam=1.0, mode="mix", seuil=None):
    c = CA.C[n]; x0, y0, x1, y1 = boite; T, N, M, O, _ = R.pose(etat, sans); P = CA.dessin(T.reshape(-1, 3), cote); q = (P - c["p"]) @ c["R"].T; px = np.stack([c["W"] / 2 + c["F"] * q[:, 0] / q[:, 2], c["H"] / 2 - c["F"] * q[:, 1] / q[:, 2]], 1).reshape(-1, 3, 2); z = (q[:, 2] * c["s"]).reshape(-1, 3) * 39.37
    px = (px - np.array([x0, y0])) * k; W, H = int((x1 - x0) * k), int((y1 - y0) * k); l = np.array([.3 * cote, .5, .6]); l /= np.linalg.norm(l); ok = (z > 5).all(1); img, prof, ident, nor = R.CL.raster(px[ok], z[ok], N[ok], M[ok], O[ok], W, H, l); b = R.CL.bords(prof, ident, nor, ez=.8)
    a = R.Image.open(PH[n]).convert("RGB").crop((x0, y0, x1, y1)).resize((W, H), R.Image.LANCZOS); a = np.asarray(a, float) / 255; a = a ** gam; s = a.copy(); s[b] = (1, .1, .1); r = np.where((ident >= 0)[..., None], img, .55); im = np.concatenate([a, s, r], 1) if mode == "tout" else np.concatenate([a, s], 1) if mode == "deux" else s
    R.regle(R.png(im), (x0, y0, x0 + im.shape[1] / k, y1), k).save(sortie); return prof, ident

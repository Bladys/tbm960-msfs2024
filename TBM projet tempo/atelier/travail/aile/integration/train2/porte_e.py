# bord avant de la porte de jambe : photo e contre contours (ancien, nouveau), et photo b
import ch, numpy as np, phe, cotes_aile as G, importlib.util, sys
np.set_printoptions(precision=2, suppress=True, linewidth=200)
sp = importlib.util.spec_from_file_location("vieux", ch.U + "src/cotes_aile.py"); V = importlib.util.module_from_spec(sp); sp.loader.exec_module(V)
J = G.de_ferme("porte_jambe"); BASE = np.array([G.X_JAMBE, G.Y_BAS_FUT, G.A_JAMBE])
def dense(C, n=400): C = np.asarray(C, float); C = np.vstack([C, C[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; x = np.linspace(0, s[-1], n); return np.stack([np.interp(x, s, C[:, i]) for i in range(2)], 1)
def repos(xa): P = G.PEAU.point(np.asarray(G.uv(xa[:, 0], xa[:, 1], "b"), float)); return P @ J[:3, :3].T + J[:3, 3]
Z = 6.335; PH = np.array([(690, 0), (585, 200), (470, 385), (410, 490), (345, 640), (240, 820), (160, 970), (110, 1060), (75, 1150), (65, 1300), (66, 1500)], float) / Z + np.array([340 + .0, 328.57])      # bord avant releve sur z_e_boucle
for nom, C in (("ancien", V.PORTE_JAMBE), ("nouveau", G.PORTE_JAMBE)):
    xa = dense(C); P = repos(xa); px, z = phe.pix(P - BASE); print(nom, "echelle %.1f px/in" % (phe.CAM[6] / z.mean()))
    for q in PH:
        d = px - q; k = np.abs(d[:, 1]) < 2.0; k &= xa[:, 1] > -158; i = np.nonzero(k)[0]; j = i[np.abs(d[i, 0]).argmin()] if len(i) else None
        if j is not None: print("   photo (%.1f, %.1f) modele x_px %.1f ecart %+.1f px ; point ferme x %.2f a %.2f, repos y %.2f" % (*q, px[j, 0], d[j, 0], *xa[j], P[j, 1]))

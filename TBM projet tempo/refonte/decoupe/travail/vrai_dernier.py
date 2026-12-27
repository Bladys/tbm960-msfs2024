# le dernier niveau reellement exporte, mesure avec le banc : ecrit tmp_dernier/<nom>.npz au format du banc
#   python vrai_dernier.py <dossier de modeles> <nom> [niveau=4]
import sys; sys.path.insert(0, "refonte/decoupe/travail"); from banc_dernier import *; from rapide import SC
q = int(sys.argv[3]) if len(sys.argv) > 3 else 4; S = {}
for m in DC.MODELES:
    L = [s for s in SC.charge([m[7:]], {}, niveau=q, dossier=sys.argv[1]) if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_"))]; X = np.concatenate([s["V"] for s in L]).astype(float); a = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1); S[m] = X[a > 1e-7]; print(m, len(X), "triangles", {(s["noeud"], s["mat"]): len(s["V"]) for s in L}, "boite", X.min((0, 1)).round(2), X.max((0, 1)).round(2))
np.savez(D2 + "/%s.npz" % sys.argv[2], **S)
A = images(REF, CAM); plein = A < 1e5; B = images(np.concatenate(list(S.values())), CAM); trou = plein & (B > A + .25); g5, g10 = erode(trou, 4), erode(trou, 8); print("%s niveau %d : manque %.3f %%, plus de 16 cm %.3f %%, plus de 32 cm %.3f %% ; pire vue %.2f %%" % (sys.argv[2], q, 100 * trou.sum() / plein.sum(), 100 * g5.sum() / plein.sum(), 100 * g10.sum() / plein.sum(), 100 * (g5.sum((1, 2)) / plein.sum((1, 2))).max()))

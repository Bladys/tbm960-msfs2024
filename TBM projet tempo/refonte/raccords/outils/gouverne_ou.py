import sys, os, numpy as np
sys.path.insert(0, "refonte/avion/src"); import anneaux as N; from gltf_np import Modele
def lit(f):
    z = Modele(f)
    for nom, (i0, k0), mt, X, J in z.morceaux():
        a = z.j["meshes"][z.N[i0]["mesh"]]["primitives"][k0]["attributes"]
        if "TEXCOORD_0" in a and len(J) and nom.startswith("QUEUE_DIRECTION"): yield nom, N.image(z, mt), X[J] / N.PO, np.asarray(z.lit(a["TEXCOORD_0"]))[J]
for f in sys.argv[1:]:
    for nom, im, T, U in lit(f):
        q = N.gouverne(nom, im, T, U) if im else np.zeros(len(T), bool); print(os.path.basename(f), nom, im, len(T), "choisis", int(np.sum(q)), "boite", T.reshape(-1, 3).min(0).round(1), T.reshape(-1, 3).max(0).round(1), *( ("REGION", T[q].reshape(-1, 3).min(0).round(2), T[q].reshape(-1, 3).max(0).round(2)) if np.any(q) else ()))

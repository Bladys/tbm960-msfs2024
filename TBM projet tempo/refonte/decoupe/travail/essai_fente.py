import sys
sys.path.insert(0, "refonte/decoupe")
from essai_niveaux import *
import fente_tablette as FT
from gltf_np import Modele
g = geo(); r = FT.perce(g.P, g.C, g.N, g.U); P, C, N, U, s, neuf = r; print("triangles", len(g.C), "->", len(C), "neufs", neuf.sum(), "sommets", len(g.P), len(P)); X = P[C][neuf]
m = Modele("refonte/avion/reference_model/TBM960_FUSELAGE_LOD0.gltf")
for n, (i, k), mt, V, I in m.morceaux():
    if n != "CABINE_MESH": continue
    Y = V[I]; w = (np.abs(Y[:, :, 2] + 2.8664) < 2e-3).all(1) & (Y[:, :, 0] > -.41).all(1) & (Y[:, :, 0] < -.16).all(1) & (Y[:, :, 1] > .45).all(1) & (Y[:, :, 1] < .53).all(1)
    if not w.any(): continue
    p = m.j["meshes"][m.N[i]["mesh"]]["primitives"][k]["attributes"]; uv = np.array(m.lit(p["TEXCOORD_0"]))[I[w]] * [1, -1] + [0, 1]; no = np.array(m.lit(p["NORMAL"]))[I[w]]; Y = Y[w]
    for q in range(len(X)):
        e = [np.abs(np.roll(X[q], z, 0)[None] - Y).max((1, 2)) for z in range(3)]; z = int(np.argmin([x.min() for x in e])); j = int(e[z].argmin()); print("triangle neuf", q, "-> ancien", j, "ecart place %.6f mm" % (e[z][j] * 1000), "image %.6f" % np.abs(np.roll(U[neuf][q].reshape(3, 2), z, 0) - uv[j]).max(), "normale %.6f" % np.abs(np.roll(N[neuf][q].reshape(3, 3), z, 0) - no[j]).max())
print("ouverte avant", FT.ouverte(g.X[g.modele == "TBM960_CABINE"]), "apres", FT.ouverte(P[C]), "| deuxieme passage :", FT.perce(P, C, N, U))

import sys; sys.argv = ["x", "planche"]
import io, contextlib, numpy as np
with contextlib.redirect_stdout(io.StringIO()): import mouvement as M
import geo as G, os
np.set_printoptions(precision=3, suppress=True)
f = G.Modele(os.path.join(M.FUS, "TBM960_FUSELAGE_LOD0.gltf")); q = G.Modele(os.path.join(G.MOD, "TBM960_POSTE_LOD0.gltf")); L = []
for m in (f, q):
    for nom, cle, mat, X, I in m.morceaux(None):
        a = m.ancetres(cle[0])
        if "PORTE_PILOTE" in a or "PANEL_COLLISION" in a or any("MASQUE" in x for x in a): continue
        T = X[I]; k = ((T.min(1) < M.hi) & (T.max(1) > M.lo)).all(1)
        if k.any(): L.append((m.N[cle[0]]["name"], mat.get("name"), T[k]))
for p in (46.9, 20, 0):
    T = M.pieces(p)["TAB_CORPS"]; E = M.aretes(T)
    for n, mt, W in L:
        x = np.r_[M.segments(E, W), M.segments(M.aretes(W), T)]
        if len(x): print(p, n, mt, len(x), "x", x[:, 0].min(), x[:, 0].max(), "y", x[:, 1].min(), x[:, 1].max(), "z", x[:, 2].min(), x[:, 2].max()); h = np.histogram(x[:, 2], np.arange(-2.92, -2.62, .02)); print("     ", dict(zip(h[1].round(2), h[0])))
LOG = M.LOG
for n, mt, W in L:
    x = np.r_[M.segments(M.aretes(LOG), W), M.segments(M.aretes(W), LOG)]
    if len(x): h = np.histogram(x[:, 2], np.arange(-2.92, -2.62, .02)); print("fourreau", n, mt, dict(zip(h[1].round(2), h[0])))

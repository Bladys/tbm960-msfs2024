"""Coupe des pieces voisines par un plan (rail, t mm) ou par la peau, tous etats ; dessine le contour de ma piece et les coupes.
blender ... coupes.py -- ens.blend sortie.npz"""
import sys, os; sys.dont_write_bytecode = True
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO)
import chemin, famille as FA, bpy, numpy as np, mouvement as K, cotes_aile as G, pieces_aile_peau as P
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; R = {}
def maille(n):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; me.calc_loop_triangles(); return o["os"], np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN, np.array([t.vertices[:] for t in me.loop_triangles])
def coupe(V, T, f):      # f(V) : distance signee
    d = f(V); s = d[T]; k = np.nonzero((s.min(1) < 0) & (s.max(1) >= 0))[0]; S = []
    for i in k:
        q = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (s[i, a] < 0) != (s[i, b] < 0): w = s[i, a] / (s[i, a] - s[i, b]); q.append(V[T[i, a]] * (1 - w) + V[T[i, b]] * w)
        if len(q) == 2: S.append(q)
    return np.array(S).reshape(-1, 2, 3)
def boite(V, b): return ((V > b[0]) & (V < b[1])).all(1).any()
def lot(cle, f, noms, etats, b):
    L = []
    for n in noms:
        if n not in bpy.data.objects: continue
        os_, V, T = maille(n)
        for e in etats:
            M = K.etat(**e)[os_]; W = V @ M[:3, :3].T + M[:3, 3]; c = W[T].mean(1); k = ((W[T].max(1) > b[0]) & (W[T].min(1) < b[1])).all(1); L.append(coupe(W, T[k], f))
    R[cle] = np.concatenate(L) if L else np.zeros((0, 2, 3)); print(cle, len(R[cle]), R[cle].reshape(-1, 3).min(0) if len(R[cle]) else "", R[cle].reshape(-1, 3).max(0) if len(R[cle]) else "")
N = [o.name for o in bpy.data.objects if o.type == "MESH"]; vo = [dict(volet=v) for v in (0, .05, .1, .2, .294, .4, .6, .8, 1.0)]; al = [dict(aileron=a) for a in (-20, -10, 0, 7, 15)]
c = P.plan_rail(*P.LOG_E, True); O = np.asarray(P.LOG_E[0].pt(0, 0, P.LOG_E[1])); f = lambda V: (V - O) @ P.U; b = (np.array([190, -8, -178.0]), np.array([203, 2, -160.0]))
lot("E_volet", f, [n for n in N if n.startswith("MVOLET") or n.startswith("VOLET")], vo, b); lot("E_gauch", f, [n for n in N if n.startswith("COMMANDE") or n.startswith("SPOILER") or n.startswith("AILERON")], al, b); lot("E_moi", f, [n for n in N if n.startswith("AILE_")], [{}], b)
O2 = np.asarray(P.LOG_I[0].pt(0, 0, P.LOG_I[1])); f = lambda V: (V - O2) @ P.U; b = (np.array([28, -28, -185.0]), np.array([42, -12, -164.0]))
lot("I_volet", f, [n for n in N if n.startswith("MVOLET") or n.startswith("VOLET")], vo, b); lot("I_moi", f, [n for n in N if n.startswith("AILE_")], [{}], b)
f = lambda V: V[:, 1] - G.y_bas(V[:, 0], V[:, 2]); tr = [dict(train=t) for t in np.linspace(0, 1, 13)]
b = (np.array([75, -24, -168.0]), np.array([86, -14, -142.0])); lot("col", f, [n for n in N if n.startswith("PORTE_COL")], tr, b); lot("support", f, [n for n in N if n.startswith("PORTE_SUPPORT") or n == "PORTE_COLS_VIS"], [{}], b); lot("porte", f, [n for n in N if n.startswith("PORTE_") and n not in ("PORTE_COL_AV", "PORTE_COL_AR", "PORTE_SUPPORT_AV", "PORTE_SUPPORT_AR")], [dict(train=0), dict(train=1)], b)
np.savez(A[1], **R)

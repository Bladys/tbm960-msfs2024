# -*- coding: utf-8 -*-
"""Meme travail que allonger_trappes.py (bout plie redresse, puis rallonge), dans les fichiers Blender du projet :
    blender -b --factory-startup fichier.blend --python allonger_trappes_blend.py -- sortie.blend
Deux coupes a un centieme de pouce l'une de l'autre juste avant le bord arriere, puis tout ce qui est derriere recule en suivant la peau du ventre. Tout se calcule en repere avion, trappes fermees."""
import bpy, bmesh, sys, os, json
import numpy as np
from mathutils import Vector
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import allonger_trappes as A, cotes_train as K
FIN = .01; ZUP = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.0]])                   # Blender (x, y, z) -> modele (x, z, -y)


def ferme_gltf(nom):
    """Rotation et origine de la trappe fermee, lues dans le modele du jeu (premiere cle : train rentre)."""
    f = os.path.join(ICI, "..", "projet", "model", "TBM960_TRAIN_LOD0.gltf"); g = json.load(open(f, encoding="utf-8")); B = open(f.replace(".gltf", ".bin"), "rb").read(); r = {}
    for a in g["animations"]:
        for c in a["channels"]:
            if g["nodes"][c["target"]["node"]]["name"] == nom:
                q = g["accessors"][a["samplers"][c["sampler"]]["output"]]; v = g["bufferViews"][q["bufferView"]]; r[c["target"]["path"]] = np.frombuffer(B, np.float32, A.NC[q["type"]], v.get("byteOffset", 0) + q.get("byteOffset", 0)).astype(float)
    return A.rotation(r["rotation"]), r["translation"]


def carte(o):
    """(R, t) : point du maillage (metres) -> repere avion en pouces, trappe fermee ; et le cote de la trappe."""
    if o.name.startswith("TRAIN_PORTE_"): R, O = ferme_gltf(o.name[:13]); return R @ ZUP / .0254, O / .0254, 1 if o.name[12] == "G" else -1
    c = 1 if o.name.endswith("G") else -1; M = np.array(o.matrix_world); F = np.linalg.inv(K.m_porte(c, K.ouverture(c))); R = ZUP @ M[:3, :3] / .0254; t = ZUP @ M[:3, 3] / .0254      # fichiers de travail : maillage en repere avion, trappe ouverte
    return F[:3, :3] @ R, F[:3, :3] @ t + F[:3, 3], c


def rallonge(o):
    R, t, cote = carte(o); Ri = np.linalg.inv(R); m = o.data; W = np.array([v.co for v in m.vertices]) @ R.T + t; p, d = K._charniere(cote); U = np.array([-cote, 0, 0.0]); U -= (U @ d) * d; U /= np.linalg.norm(U); u = (W - p) @ U
    fin = A.PLI - W[:, 2].min(); av = W[:, 2] > A.PLI + 1; ecart = W[av, 1].min() - A.peau(0, A.PLI)
    if fin > 10: return "deja rallongee"
    assert 5.4 < fin < 6.8 and -.4 < ecart < 1.5 and -.4 < u.min() < .3 and 5.8 < u.max() < 6.8, (o.name, fin, ecart, u.min(), u.max())
    loin = fin < 6.5
    if loin: q = W[:, 2] < A.PLI; W[q, 1] = A.peau(W[q, 0], W[q, 2]); coupe, dl = min(A.COUPE, fin - .3), A.RALLONGE + 6.65 - fin
    else: W, _ = A.deplie(W, np.zeros_like(W) + (0, 1, 0), u); coupe, dl = A.COUPE, A.RALLONGE
    b = bmesh.new(); b.from_mesh(m); b.verts.ensure_lookup_table()
    for v, q in zip(b.verts, (W - t) @ Ri.T): v.co = Vector(q)
    s = lambda v: float(R[2] @ np.array(v.co) + t[2]) - A.PLI; no = Vector(R[2]).normalized()
    for c in (coupe, coupe + FIN):
        co = Ri @ (np.array([0, 0, A.PLI - c]) - t); bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], dist=1e-7, plane_co=Vector(co), plane_no=no)
    ar = {v for v in b.verts if s(v) < -coupe - FIN / 2}; bord = {v for v in b.verts if abs(s(v) + coupe) < 1e-3}; uv = b.loops.layers.uv.active; n = 0
    for f in b.faces:
        X, D = [l for l in f.loops if l.vert in bord], [l for l in f.loops if l.vert in ar]
        if X and D:
            if uv and len(X) == 2 and len(D) == 2 and len(f.loops) == 4:
                for e in D: a = min(X, key=lambda l: (l.vert.co - e.vert.co).length); e[uv].uv = e[uv].uv + (a[uv].uv - e[uv].uv) * (A.REPLI * dl / FIN)
            n += 1
    rec = Vector(Ri @ np.array([0, -A.PENTE * dl, -dl]))
    for v in ar: v.co += rec
    b.to_mesh(m); b.free(); m.update(); W = np.array([v.co for v in m.vertices]) @ R.T + t
    return "%d faces ajoutees, bord a %.2f du pli, plus bas sous la peau : %.3f pouce" % (n, A.PLI - W[:, 2].min(), (A.peau(W[:, 0], W[:, 2]) - W[:, 1])[W[:, 2] < A.PLI].max())


def redresse(o):
    """Petite piece posee sur le bout plie (patin de la trappe droite, dans les fichiers de travail) : elle remonte avec lui."""
    R, t, cote = carte(o); Ri = np.linalg.inv(R); m = o.data; W = np.array([v.co for v in m.vertices]) @ R.T + t; h = W[:, 1].mean() - A.peau(W[:, 0], W[:, 2]).mean()
    if h > .1: return "deja redressee"
    Q, _ = A.deplie(W, np.zeros_like(W) + (0, 1, 0), np.full(len(W), 5.0))
    for v, q in zip(m.vertices, (Q - t) @ Ri.T): v.co = Vector(q)
    m.update(); return "remontee de %.2f pouce" % (Q[:, 1] - W[:, 1]).mean()


def fait(): return [(o.name, redresse(o)) for o in list(bpy.data.objects) if o.type == "MESH" and o.name == "TRAPPE_PATIN"] + [(o.name, rallonge(o)) for o in list(bpy.data.objects) if o.type == "MESH" and (o.name.startswith(("TRAIN_PORTE_D_MESH", "TRAIN_PORTE_G_MESH")) or o.name in ("TRAPPE_PORTE_D", "TRAPPE_PORTE_G"))]


if __name__ == "__main__":
    F = fait()
    for f in F: print("TRAPPE", *f)
    if F and "--" in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index("--") + 1], copy=True, compress=True); print("TRAPPE enregistre")

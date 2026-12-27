import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("construire_train.py", [
('def tailles():\n', '''def points(L):
    """Nombre de points que verra le jeu : un sommet compte une fois par couple (normale, place sur la planche) different."""
    from niveaux import lis
    s = 0
    for o in L:
        me = o.data; co = np.round(lis(me.vertices, "co", 3) / IN * 2000).astype(np.int64); w = np.unique(co, axis=0, return_inverse=True)[1].ravel(); uv = lis((me.uv_layers.get("UVMap2") or me.uv_layers.active).data, "uv", 2); s += len(np.unique(np.c_[w[lis(me.loops, "vertex_index", 1, np.int32)], np.round(lis(me.corner_normals, "vector", 3) * 500).astype(np.int64), np.round(uv * 8192).astype(np.int64)], axis=0))
    return s


def tailles():
'''),
('    for o in PIECES:\n        if len(o.data.polygons) and "decor" not in o and o["atlas"] in "TSR": soude_normales(o, 20.0 if o.get("normales") == "champ" else 12.0)\n',
 '    L = [o for o in PIECES if len(o.data.polygons) and "decor" not in o and o["atlas"] in "TSR"]; avant = points(L)\n    for o in L: soude_normales(o, 20.0 if o.get("normales") == "champ" else 12.0)\n    print("points : %d avant la soudure des normales, %d apres" % (avant, points(L)), flush=True)\n'),
])

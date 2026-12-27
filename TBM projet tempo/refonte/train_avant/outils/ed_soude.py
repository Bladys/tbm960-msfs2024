import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("construire_train.py", [
('def tailles():\n', '''def soude_normales(o, angle):
    """A chaque sommet, les coins dont les normales sont a moins de angle degres l'une de l'autre prennent la meme, moyenne ponderee par l'aire : le jeu ne dedouble plus le sommet. La lumiere d'une grande face ne change pas, son aire l'emporte."""
    from niveaux import lis
    me = o.data; vi = lis(me.loops, "vertex_index", 1, np.int32); N = lis(me.corner_normals, "vector", 3).astype(float); lt = lis(me.polygons, "loop_total", 1, np.int32); aire = np.repeat(lis(me.polygons, "area", 1), lt).astype(float) + 1e-12; M = N.copy(); actif = np.ones(len(vi), bool); z = math.cos(math.radians(angle)); nv = len(me.vertices)
    while actif.any():
        i = np.nonzero(actif)[0]; i = i[np.lexsort((-aire[i], vi[i]))]; p = np.r_[True, vi[i][1:] != vi[i][:-1]]; rep = np.zeros(nv, int); rep[vi[i][p]] = i[p]; k = i[(N[i] * N[rep[vi[i]]]).sum(1) >= z]; R = np.stack([np.bincount(vi[k], N[k, a] * aire[k], nv) for a in range(3)], 1); M[k] = R[vi[k]]; actif[k] = False
    M /= np.maximum(np.linalg.norm(M, axis=1), 1e-12)[:, None]; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.normals_split_custom_set(M.tolist()); me.update()


def tailles():
'''),
('    RAYONS, O_MIN, O_MAX, A_VUE = 320, .0045, float(OPT.get("omax", .04)), float(OPT.get("avue", .10)); P =', '    RAYONS, O_MIN = 320, .0045; SEUILS = dict(S=(.06, .30)); COMMUN = float(OPT.get("omax", .04)), float(OPT.get("avue", .10)); P ='),
('vu = (h >= O_MIN) & ((h >= O_MAX) | (a * h >= A_VUE)); n = len(vu)', 'O_MAX, A_VUE = SEUILS.get(o["atlas"], COMMUN); vu = (h >= O_MIN) & ((h >= O_MAX) | (a * h >= A_VUE)); n = len(vu)'),
('ouverture sous O_MAX et ouverture x aire sous A_VUE mm2). Les triangles', 'ouverture sous O_MAX et ouverture x aire sous A_VUE mm2 ; seuils plus hauts pour le logement, que l\'on voit de plus loin). Les triangles'),
('        print("triangles gardes", bilan, "total", sum(bilan.values()))\n', '        print("triangles gardes", bilan, "total", sum(bilan.values()))\n    for o in PIECES:\n        if len(o.data.polygons) and "decor" not in o and o["atlas"] in "TSR": soude_normales(o, 20.0 if o.get("normales") == "champ" else 12.0)\n'),
])

import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("exporter_train.py", [
('class Niveaux(Export):\n    """Export dont les niveaux 1 a 4 sont allegees piece par piece, a ecart controle."""\n', '''def soude_coins(o, angle=1.5):
    """Prepare un maillage pour l'exporteur, qui compte un point par (sommet, normale au dix millieme, place sur l'image) different. Blender range les normales sur 16 bits, dans un repere propre a chaque eventail de faces :
    deux coins de meme normale en sortent differents au dix millieme et le point est double une fois sur deux. Ici les sommets confondus n'en font plus qu'un, les normales a moins de angle degres deviennent exactement egales
    (moyenne ponderee par l'aire) et sont gardees en vecteurs libres, sans codage. Ni la forme ni la lumiere ne changent."""
    me = o.data; co = lis(me.vertices, "co", 3); _, pre, w = np.unique(np.round(co / 2e-6).astype(np.int64), axis=0, return_index=True, return_inverse=True); w = w.ravel(); vi = w[lis(me.loops, "vertex_index", 1, np.int32)]; lt = lis(me.polygons, "loop_total", 1, np.int32); st = lis(me.polygons, "loop_start", 1, np.int32)
    N = lis(me.corner_normals, "vector", 3).astype(float); uv = np.round(lis(me.uv_layers["UVMap"].data, "uv", 2).astype(float) * 32768) / 32768; aire = np.repeat(lis(me.polygons, "area", 1), lt).astype(float) + 1e-14; mi = lis(me.polygons, "material_index", 1, np.int32)
    M = N.copy(); actif = np.ones(len(vi), bool); z = math.cos(math.radians(angle)); nv = len(pre)
    while actif.any():
        i = np.nonzero(actif)[0]; i = i[np.lexsort((-aire[i], vi[i]))]; p = np.r_[True, vi[i][1:] != vi[i][:-1]]; rep = np.zeros(nv, int); rep[vi[i][p]] = i[p]; k = i[(N[i] * N[rep[vi[i]]]).sum(1) >= z]; R = np.stack([np.bincount(vi[k], N[k, a] * aire[k], nv) for a in range(3)], 1); M[k] = R[vi[k]]; actif[k] = False
    M /= np.maximum(np.linalg.norm(M, axis=1), 1e-12)[:, None]; F, L = [], []
    for s, n in zip(st.tolist(), lt.tolist()):
        f = vi[s:s + n].tolist()
        if len(set(f)) == n: F.append(f); L.append(np.arange(s, s + n))
    garde = np.array([len(set(vi[s:s + n].tolist())) == n for s, n in zip(st.tolist(), lt.tolist())]); L = np.concatenate(L); n = bpy.data.meshes.new(me.name + "_n"); n.from_pydata(co[pre].tolist(), [], F); n.uv_layers.new(name="UVMap").data.foreach_set("uv", uv[L].astype(np.float32).ravel())
    for m in me.materials: n.materials.append(m)
    n.polygons.foreach_set("material_index", mi[garde]); n.polygons.foreach_set("use_smooth", [True] * len(F)); n.update(); assert len(n.loops) == len(L), "coins perdus"; V = M[L].astype(np.float32); libre = True
    try:
        n.attributes.new("custom_normal", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", V.ravel()); n.update(); libre = np.abs(lis(n.corner_normals, "vector", 3) - V).max() < 2e-5
    except Exception as e: print("   normales libres impossibles :", e); libre = False
    if not libre:
        if "custom_normal" in n.attributes: n.attributes.remove(n.attributes["custom_normal"])
        n.normals_split_custom_set(V.tolist()); n.update()
    msfs.couleur_blanche(n); nom = me.name; o.data = n; bpy.data.meshes.remove(me); n.name = nom; return libre


class Niveaux(Export):
    """Export dont les niveaux 1 a 4 sont allegees piece par piece, a ecart controle."""
    LIBRES = [0, 0]

    def groupe(self, noms, nom, coll, parent, q, niv, prets=()):
        o = super().groupe(noms, nom, coll, parent, q, niv, prets)
        if o and nom != "ROUE_COLLISION": self.LIBRES[not soude_coins(o)] += 1
        return o

'''),
])

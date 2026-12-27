# -*- coding: utf-8 -*-
"""Passage d'une piece de l'aile gauche a l'aile droite : symetrie par rapport au plan x = 0, faces retournees, normales des coins gardees. Une etiquette garde son sens de lecture."""
import numpy as np
S4 = np.diag([-1.0, 1.0, 1.0, 1.0])


def matrice(M): return S4 @ np.asarray(M, float) @ S4


def maillage(me, etiquette=False):
    """retourne sur place un maillage Blender (x de Blender = x de l'avion)."""
    n = len(me.loops); a = np.empty(3 * n, np.float32); me.corner_normals.foreach_get("vector", a); a = a.reshape(-1, 3); a[:, 0] *= -1
    t = me.attributes.get("nrm_") or me.attributes.new("nrm_", "FLOAT_VECTOR", "CORNER"); t.data.foreach_set("vector", a.ravel())
    if "custom_normal" in me.attributes: me.attributes.remove(me.attributes["custom_normal"])
    c = np.empty(3 * len(me.vertices), np.float32); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); c[:, 0] *= -1; me.vertices.foreach_set("co", c.ravel()); me.flip_normals(); me.update()
    if etiquette and "DECOR" in me.uv_layers:
        d = me.uv_layers["DECOR"].data; u = np.empty(2 * n, np.float32); d.foreach_get("uv", u); u = u.reshape(-1, 2); u[:, 0] = 1 - u[:, 0]; d.foreach_set("uv", u.ravel())
    a = np.empty(3 * n, np.float32); me.attributes["nrm_"].data.foreach_get("vector", a); me.normals_split_custom_set(a.reshape(-1, 3).tolist()); me.attributes.remove(me.attributes["nrm_"]); me.update()
    f = np.empty(3 * len(me.polygons), np.float32); me.polygons.foreach_get("normal", f); f = f.reshape(-1, 3); p = np.repeat(np.arange(len(me.polygons)), [q.loop_total for q in me.polygons]); b = np.empty(3 * n, np.float32); me.corner_normals.foreach_get("vector", b); k = (b.reshape(-1, 3) * f[p]).sum(1)
    return float(np.mean(k < -.2))                                               # part des coins dont la normale regarde a l'envers (0 attendu)

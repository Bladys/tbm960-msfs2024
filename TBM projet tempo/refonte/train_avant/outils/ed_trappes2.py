# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, __file__.replace("\\", "/").rsplit("ed_", 1)[0])
from edite import edite
edite("pieces_train_trappes.py", [
    ("from peau_ventre import y_peau\nimport fonte as S\n", "from peau_ventre import y_peau, normale_peau\nimport fonte as S\nimport atlas as AT\n"),
    ("        if e.use_edge_sharp and (k[e.vertices[0]] or k[e.vertices[1]]): e.use_edge_sharp = False\n    return o\n",
     "        if e.use_edge_sharp and (k[e.vertices[0]] or k[e.vertices[1]]): e.use_edge_sharp = False\n    return normales_peau(o, c)\n"
     "\n\n"
     "def normales_peau(o, c):\n"
     "    \"\"\"Dehors, les normales du panneau sont exactement celles de la peau du ventre : porte fermee, les reflets passent de l'une a l'autre sans cassure.\"\"\"\n"
     "    AT.normales_ponderees(o); me = o.data; nl = len(me.loops); vi, co, n, mi, tt = np.empty(nl, np.int32), np.empty(3 * len(me.vertices)), np.empty(3 * nl, np.float32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32)\n"
     "    me.loops.foreach_get(\"vertex_index\", vi); me.vertices.foreach_get(\"co\", co); me.corner_normals.foreach_get(\"vector\", n); me.polygons.foreach_get(\"material_index\", mi); me.polygons.foreach_get(\"loop_total\", tt); co = co.reshape(-1, 3); n = n.reshape(-1, 3).astype(float)\n"
     "    M = ouvre(c); H = (np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1) / IN - M[:3, 3]) @ M[:3, :3]; noir = np.repeat(np.array([m.name == NOIR for m in me.materials])[mi], tt); N = {}\n"
     "    for i in np.unique(vi[noir]):\n"
     "        x, y, a = H[i]\n"
     "        if abs(y - y_peau(x, a)) < .004: q = M[:3, :3] @ normale_peau(x, a); N[i] = (q[0], -q[2], q[1])\n"
     "    for l in np.nonzero(noir)[0]:\n"
     "        if vi[l] in N: n[l] = N[vi[l]]\n"
     "    me.normals_split_custom_set(n.tolist()); me.update(); o[\"normales\"] = \"champ\"; return o\n"),
])

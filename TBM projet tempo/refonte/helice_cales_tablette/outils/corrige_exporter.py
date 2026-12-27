# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/"
t = open(S + "exporter.py", encoding="utf-8").read().replace("\r\n", "\n")
fv = t[t.index("def faces_visibles(rayons=56):"):t.index("# ------------------------------------------------------------------ masque des ilots UV")]
remplace(S + "exporter.py", [
('from mathutils.bvhtree import BVHTree\n', ''),
('''        "ETIQUETTE": (1, 0, 0), "PIED": (.45, .20, 0), "CONTREPOIDS": (.40, .14, 0)}
PART0 = {"FAISCEAUX_DEGIVRAGE": .46}                 # premier niveau : pieces allegees, le cone les cache
''', '''        "ETIQUETTE": (1, 0, 0), "PIED": (.45, .20, 0), "CONTREPOIDS": (.40, .14, 0), "MASSES_EQUILIBRAGE": (.4, 0, 0)}
'''),
('# ------------------------------------------------------------------ pose de repos et faces jamais visibles\n', '# ------------------------------------------------------------------ pose de repos (les faces que personne ne voit ont ete retirees par construire.py, avant le rangement des planches)\n'),
('EXT = [o for o in SRC.values() if o["groupe"] in ("MECANISME", "PALES")]\n\n\n' + fv, 'EXT = [o for o in SRC.values() if o["groupe"] in ("MECANISME", "PALES")]\n\n'),
('''    v = VIS.get(o.name)
    if v is not None and not v.all():
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~v)[0]], context="FACES"); bm.to_mesh(me); bm.free()
''', ''),
('''def coque(q, mat, teinte=False, rentre=0.0):
    k = dict(PC.UV_CONE)
    if teinte:                                        # version haute vitesse : pastille du cone dans l'atlas des pales
        x0, y0, w, h = C.TEINTE_CONE; f = lambda x, y: ((x0 + 20 + (x + 7) / 14 * (w - 40)) / TA, (y0 + 20 + (y / PC.M_TOTAL) * (h - 40)) / TA)
        k = dict(uv_ext=f, uv_int=f, uv_bord=lambda s, j: f(j, s % PC.M_TOTAL))
    o = PC.coque(q, nom="t_coque", **k)''', '''UV_CONE = PC.uv_range(json.loads(SC["UV_CONE"]))      # place de chaque morceau de la coque dans la planche, releve par construire.py


def coque(q, mat, teinte=False, rentre=0.0):
    f = UV_CONE
    if teinte:                                        # version haute vitesse : pastille du cone dans l'atlas des pales
        x0, y0, w, h = C.TEINTE_CONE; f = lambda k, x, y: ((x0 + 20 + (x + 7) / 14 * (w - 40)) / TA, (y0 + 20 + (y / PC.M_TOTAL) * (h - 40)) / TA)
    o = PC.coque(q, nom="t_coque", uv=f)'''),
('''        p = PART0.get(n, 1.0) if q == 0 else PART[n][q - 1]
''', '''        p = 1.0 if q == 0 else PART[n][q - 1]
'''),
('''morceau(SRC["CLOISON_AV"], (.7, .3)[q], MAT["cone"], "FIXE")]
''', '''morceau(SRC["CLOISON_AV"], 1.0, MAT["cone"], "FIXE")]
'''),
('''# mecanisme interne, dans un fichier a part
coll = bpy.data.collections.new("TBM960_HELICE_INTERNE_LOD0"); SC.collection.children.link(coll); R = vide("TBM960_HELICE_INTERNE", "", coll)
r_ = noeud_tournant("PROP_INTERNE", "", coll, R, "HELI_"); L = [morceau(o, .5 if racine(o.name) == "BILLES_1080" else 1.0, MAT["interne"]) for o in SRC.values() if o["groupe"] == "INTERNE"]
bilan["INTERNE"] = dict(PROP_INTERNE=assemble(L, "PROP_INTERNE_MESH", coll, r_, "HELI_")); IDS["PROP_INTERNE_MESH"] = "PROP_INTERNE_MESH"; print("INTERNE", bilan["INTERNE"])

''', ''),
('for n in ("MECANISME", "PALES", "INTERNE", "CONE", "SQUELETTE", "TMP", "PRESENTATION"):', 'for n in ("MECANISME", "PALES", "CONE", "SQUELETTE", "TMP", "PRESENTATION"):'),
('comportements.inscrit(MODEL, ("TBM960_HELICE", "TBM960_HELICE_INTERNE"))', 'comportements.inscrit(MODEL, ("TBM960_HELICE",))'),
])

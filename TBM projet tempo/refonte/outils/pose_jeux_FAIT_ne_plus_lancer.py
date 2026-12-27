# -*- coding: utf-8 -*-
"""Branche la table jeux_fus.py dans la chaine du fuselage de la copie de travail. Chaque remplacement doit trouver son texte une seule fois. Une sauvegarde .avant est gardee ; relancer repart d'elle."""
import os, shutil
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "avion", "src", "fuselage")


def pose(nom, *paires):
    f = os.path.join(S, nom); a = f + ".avant"
    if not os.path.exists(a): shutil.copy2(f, a)
    s = open(a, encoding="utf-8").read()
    for x, y in paires:
        assert s.count(x) == 1, (nom, s.count(x), x[:90]); s = s.replace(x, y)
    open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(s); os.replace(f + ".neuf", f); compile(s, nom, "exec"); print("%-22s %d remplacements" % (nom, len(paires)))


pose("construire_fus.py",
     ('import atlas as AT\n', 'import atlas as AT\nimport jeux_fus as JF\n'),
     ('ATLAS = (("A", "FUSELAGE_AV", 4096), ("B", "FUSELAGE_AR", 4096), ("Q", "EMPENNAGE", 4096), ("D", "OUVRANTS", 4096), ("C", "CABINE", 4096))', 'ATLAS = tuple((l, j["mat"][7:], j["cote"]) for l, j in JF.JEUX.items())'),
     ('    for k in ("ouvert", "creux"):\n', '    for k in ("detail", "jumeau", "dedans"):                                       # detail : grain fin (jeux_fus.DETAILS) ; jumeau : piece identique deja depliee, dont celle-ci reprend les UV ; dedans : a ranger avec la cabine\n        if d.get(k): o[k] = d[k]\n    assert not d.get("detail") or (o["atlas"] in JF.JEUX and d["detail"] in JF.DETAILS), (d["nom"], "detail inconnu", d.get("detail")); assert o["atlas"] in JF.JEUX or o["atlas"] in JF.SANS_CARTE, (d["nom"], "planche inconnue", o["atlas"])\n    for k in ("ouvert", "creux"):\n'),
     ('        lots = [(o, None) for o in PIECES if o["atlas"] == lettre and len(o.data.polygons)]\n', '        lots = [(o, None) for o in PIECES if o["atlas"] == lettre and len(o.data.polygons) and not o.get("jumeau")]\n'),
     ('mini=dict(A=.17, B=.24, Q=.20, D=.17, C=.12).get(lettre, .17))      # trois pixels en travers au moins\n', 'mini=JF.JEUX[lettre]["mini"])      # trois pixels en travers au moins\n    for o in [x for x in PIECES if x.get("jumeau")]:                                # piece jumelle : memes UV que son modele, sans place de plus sur la planche\n        a = bpy.data.objects[o["jumeau"]]; assert len(a.data.loops) == len(o.data.loops) and a["atlas"] == o["atlas"], (o.name, "pas la jumelle de", a.name)\n        v = [np.empty(len(q.data.loops), np.int32) for q in (a, o)]\n        for q, w in zip((a, o), v): q.data.loops.foreach_get("vertex_index", w)\n        assert (v[0] == v[1]).all(), (o.name, "faces dans un autre ordre que", a.name); u = np.empty(2 * len(a.data.loops), np.float32); a.data.uv_layers["UVMap"].data.foreach_get("uv", u); o.data.uv_layers["UVMap"].data.foreach_set("uv", u); o.data.update()\n'))

pose("cuire_fus.py",
     ('import mouvement_fus as K\n', 'import mouvement_fus as K\nimport jeux_fus as JF\n'),
     ('LETTRES = ARGS[1] if len(ARGS) > 1 else "ABQDC"', 'LETTRES = ARGS[1] if len(ARGS) > 1 else JF.LETTRES'),
     ('(o.get("atlas") in ("E", "I", "J") or', '(o.get("atlas") in ("E", "I", "J", "U") or'),
     ('JEUX = dict(A=("fuselage_av", CU.TA), B=("fuselage_ar", CU.TA), Q=("empennage", CU.TA), D=("ouvrants", CU.TA), C=("cabine", CU.TA)); TOUT = [o for o in bpy.data.objects if o.type == "MESH"]\n', 'JEUX = {l: (j["nom"], CU.TA * j["cote"] // 4096) for l, j in JF.JEUX.items()}; TOUT = [o for o in bpy.data.objects if o.type == "MESH"]\nfor o in TOUT:                                                                 # jumelles : elles font de l\'ombre, mais rien n\'est cuit pour elles\n    if o.get("jumeau"): o["atlas"] = "Z"\nOMBRENT = set(JEUX) | set("ZRM")\n'),
     ('voisins = [o for o in TOUT if ensemble(o) == e and o["atlas"] in JEUX]', 'voisins = [o for o in TOUT if ensemble(o) == e and o["atlas"] in OMBRENT]'))

pose("peindre_fus.py",
     ('import patine as PA, patine_fus as PF, decoration as DC\n', 'import patine as PA, patine_fus as PF, decoration as DC, jeux_fus as JF\n'),
     ('JEUX = dict(A=("fuselage_av", "TBM960_FUSELAGE_AV"), B=("fuselage_ar", "TBM960_FUSELAGE_AR"), Q=("empennage", "TBM960_EMPENNAGE"), D=("ouvrants", "TBM960_OUVRANTS"), C=("cabine", "TBM960_CABINE"))', 'JEUX = {l: (j["nom"], j["mat"]) for l, j in JF.JEUX.items()}'),
     ('def principal(T, SORTIE, LETTRES="ABQDC"):', 'def principal(T, SORTIE, LETTRES=JF.LETTRES):'),
     ('getattr(PF, dict(A="peau", B="peau", Q="empennage", D="ouvrants", C="cabine")[L])(', 'getattr(PF, JF.JEUX[L]["patine"])('),
     ('ecris(demi_comp(comp(ao, orm)[fond], pe[fond]), sortie, "COMP", SORTIE); ecris(demi(nor[fond], True), sortie, "NORM", SORTIE)', 'ecris(demi_comp(comp(ao, orm)[fond], pe[fond]) if JF.JEUX[L]["comp"] < JF.JEUX[L]["cote"] else comp(ao, orm)[fond], sortie, "COMP", SORTIE); ecris(demi(nor[fond], True) if JF.JEUX[L]["norm"] < JF.JEUX[L]["cote"] else nor[fond], sortie, "NORM", SORTIE)'),
     ('sys.argv[3] if len(sys.argv) > 3 else "ABQDC")', 'sys.argv[3] if len(sys.argv) > 3 else JF.LETTRES)'))

pose("msfs.py",
     ('    for l, n in dict(A="TBM960_FUSELAGE_AV", B="TBM960_FUSELAGE_AR", Q="TBM960_EMPENNAGE", D="TBM960_OUVRANTS", C="TBM960_CABINE").items():\n', '    import jeux_fus as JF\n    for l, n in ((l, j["mat"]) for l, j in JF.JEUX.items()):\n'),
     ('    e = os.path.join(tex, "TBM960_ETIQUETTES_ALBD.png")\n', '    if os.path.exists(os.path.join(tex, JF.BANDES[0])):                          # bandes : la meme planche, une fois opaque, une fois en decalcomanie\n        M["R"] = materiau("TBM960_BANDES", "msfs_standard", tex, *JF.BANDES); M["U"] = u = materiau("TBM960_COUTURES", "msfs_decal", tex, *JF.BANDES, ombre=False); u.msfs_alpha_mode = "BLEND"\n        for k, v in dict(msfs_normal_blend_factor=1.0, msfs_occlusion_blend_factor=0.0, msfs_emissive_blend_factor=0.0).items():\n            if hasattr(u, k): setattr(u, k, v)\n    if os.path.exists(os.path.join(tex, "TBM960_MOQUETTE_ALBD.png")): M["M"] = materiau("TBM960_MOQUETTE", "msfs_standard", tex, *J("TBM960_MOQUETTE"))\n    e = os.path.join(tex, "TBM960_ETIQUETTES_ALBD.png")\n'),
     ('def immatricule(nom, apercu, image):\n', 'def detaille(m, nom, detail, tex, ppi, cote):\n    """copie de la matiere m avec un grain fin : memes images, plus un carreau raccordable repete. ppi : pixels par pouce de la planche, a densite 1."""\n    import json, jeux_fus as JF\n    if nom in bpy.data.materials: return bpy.data.materials[nom]\n    fichier, force = JF.DETAILS[detail]; q = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "details.json"), encoding="utf-8"))[detail]["cote_mm"]; d = m.copy(); d.name = nom; d.msfs_detail_normal_texture = image(os.path.join(tex, fichier), False); d.msfs_detail_normal_scale = force; d.msfs_detail_uv_scale = cote / ppi * 25.4 / q; print("  grain fin", nom, "carreau repete %.2f fois" % d.msfs_detail_uv_scale); return d\n\n\ndef immatricule(nom, apercu, image):\n'))

pose("finaliser_fus.py",
     ('import msfs, presentation as PR, articulation_fus as AF\n', 'import msfs, presentation as PR, articulation_fus as AF, jeux_fus as JF\n'),
     ('    else: m = M[l]\n', '    else:\n        m = M[l]\n        if o.get("detail"):                                                      # grain fin : toutes les pieces d\'une meme matiere detaillee ont la meme densite, sinon le grain change d\'echelle\n            k = JF.matiere_de(l, o["detail"]); d_ = DENS.setdefault(k, float(o.get("densite", 1.0))); assert abs(d_ - float(o.get("densite", 1.0))) < 1e-6, (o.name, "densite differente des autres pieces en", k); m = M.setdefault(k, msfs.detaille(m, k, o["detail"], TEX, SC["ppi_" + l] * d_, JF.JEUX[l]["cote"]))\n'),
     ('np.full(n, 1 if l == "E" else 0, np.int32)', 'np.full(n, 1 if l in JF.FILMS else 0, np.int32)'),
     ('import fermeture_karman; fermeture_karman.ajoute()', 'import fermeture_karman\nif "KARMAN_CARENAGE_NERVURE_G" in bpy.data.objects: fermeture_karman.ajoute()'),
     ('for o in [x for x in bpy.data.objects if x.type == "MESH" and len(x.data.polygons)]:\n    me = o.data; l = o["atlas"]', 'DENS = {}\nfor o in [x for x in bpy.data.objects if x.type == "MESH" and len(x.data.polygons)]:\n    me = o.data; l = o["atlas"]'))

pose("exporter_fus.py",
     ('import msfs, articulation_fus as AF, exportation as X, niveaux as NV\n', 'import msfs, articulation_fus as AF, exportation as X, niveaux as NV, jeux_fus as JF\n'),
     ('dict(A=4096, B=4096, Q=4096, D=4096, C=4096)', '{l: j["cote"] for l, j in JF.JEUX.items()}'),
     ('if SRC[n]["atlas"] not in "VEIJ"]', 'if SRC[n]["atlas"] not in JF.PERCE]'),
     ('if o["atlas"] in "VLEIJ":', 'if o["atlas"] in JF.ENTIERES:'),
     ('cab = [x for x in L if SRC[x]["atlas"] == "C" and n is None]', 'cab = [x for x in L if n is None and (SRC[x]["atlas"] in "CSM" or SRC[x].get("dedans"))]'))

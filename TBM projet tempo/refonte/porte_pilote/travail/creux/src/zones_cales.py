# -*- coding: utf-8 -*-
"""Zones de clic des trois paires de cales, dans un modele a part attache directement a l'avion.
Les cales sont attachees au tube coulissant de chaque jambe : une piece attachee a une autre. Un cas est signale ou le clic se perd dans cette situation
(devsupport.flightsimulator.com, sujet 16855). Ce modele invisible double donc leurs zones, 8 mm devant, avec les memes actions : mettre l'etat a 1 ou a 0, jamais l'inverser.
python zones_cales.py <dossier des modeles>      ecrit TBM960_CALES_ZONES.xml et TBM960_CALES_ZONES_LOD0.gltf / .bin"""
import json, os, re, sys, uuid
import numpy as np

IN = .0254; Y_SOL = lambda a: -54.0 + (a + 46.3) * -.005345
ROUES = (("AVANT", 0.0, -46.30, "Cales de roue"), ("GAUCHE", 76.26, -161.03, "Cales de roue"), ("DROITE", -76.26, -161.03, "Cales de roue"))      # contact du pneu avec le sol, avion pose, en pouces : x a gauche, a vers le nez
ECART = .008; CT = {5126: "<f4", 5123: "<u2", 5125: "<u4"}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}


def ecrit(D):
    bins, vues, accs, mailles, noeuds = b"", [], [], [], []; base = None
    def pose(a, ct, ty, cible, bornes=False):
        nonlocal bins
        d = a.astype(CT[ct]).tobytes(); vues.append(dict(buffer=0, byteLength=len(d), byteOffset=len(bins), target=cible)); bins += d + b"\0" * (-len(d) % 4)
        x = dict(bufferView=len(vues) - 1, componentType=ct, count=len(a), type=ty)
        if bornes: b = a.astype("<f4"); x.update(max=[float(v) for v in b.max(0)], min=[float(v) for v in b.min(0)])
        accs.append(x); return len(accs) - 1
    for cle, x, a, _ in ROUES:
        p = os.path.join(D, "TBM960_CALES_%s_LOD0.gltf" % cle); j = json.load(open(p, encoding="utf-8")); base = base or j; B = open(os.path.join(D, j["buffers"][0]["uri"]), "rb").read(); T = np.array((x, Y_SOL(a), a)) * IN
        def lis(i): c = j["accessors"][i]; v = j["bufferViews"][c["bufferView"]]; n = NC[c["type"]]; return np.frombuffer(B, CT[c["componentType"]], c["count"] * n, v.get("byteOffset", 0) + c.get("byteOffset", 0)).reshape(c["count"], n)
        for quoi in ("POSER", "RETIRER"):
            n = next(k for k in j["nodes"] if k["name"] == "CALES_" + quoi); assert not set(n) & {"translation", "rotation", "scale", "matrix"}, n; q = j["meshes"][n["mesh"]]["primitives"]; assert len(q) == 1 and "ASOBO_material_invisible" in j["materials"][q[0]["material"]]["extensions"]
            A = q[0]["attributes"]; P, N, U, I = lis(A["POSITION"]), lis(A["NORMAL"]), lis(A["TEXCOORD_0"]), lis(q[0]["indices"]); nom = "CALES_%s_%s" % (cle, quoi)
            mailles.append(dict(name=nom, primitives=[dict(attributes=dict(POSITION=pose(P + N * ECART + T, 5126, "VEC3", 34962, True), NORMAL=pose(N, 5126, "VEC3", 34962), TEXCOORD_0=pose(U * 0, 5126, "VEC2", 34962)), indices=pose(I, 5123, "SCALAR", 34963), material=0)]))
            noeuds.append(dict(extensions=dict(ASOBO_unique_id=dict(id=nom)), mesh=len(mailles) - 1, name=nom))
    noeuds.append(dict(children=list(range(6)), extensions=dict(ASOBO_unique_id=dict(id="TBM960_CALES_ZONES")), name="TBM960_CALES_ZONES")); f = "TBM960_CALES_ZONES_LOD0"
    g = dict(asset=base["asset"], extensionsUsed=["ASOBO_normal_map_convention", "ASOBO_unique_id", "ASOBO_material_invisible"], scene=0, scenes=[dict(name="Scene", nodes=[6])], nodes=noeuds, materials=[next(m for m in base["materials"] if "ASOBO_material_invisible" in m.get("extensions", {}))],
             meshes=mailles, accessors=accs, bufferViews=vues, buffers=[dict(byteLength=len(bins), uri=f + ".bin")])
    open(os.path.join(D, f + ".bin"), "wb").write(bins); open(os.path.join(D, f + ".gltf"), "w", encoding="utf-8", newline="\n").write(json.dumps(g, ensure_ascii=False, separators=(",", ":")))
    modele = open(os.path.join(D, "TBM960_CALES_AVANT.xml"), encoding="utf-8").read(); tete = re.search(r"\t<CompileBehaviors version=\"2\">.*?</Component>\n", modele.replace("\r\n", "\n"), re.S).group(0); assert "ASOBO_Configure_Global_Parameters" in tete
    x = '<?xml version="1.0" encoding="utf-8"?>\n<ModelInfo guid="{%s}" version="1.1">\n\t<LODS>\n\t\t<LOD minSize="0" ModelFile="%s.gltf"/>\n\t</LODS>\n%s' % (uuid.uuid5(uuid.NAMESPACE_URL, "rays-aircraft-tbm960-nez/TBM960_CALES_ZONES"), f, tete)
    x += "\t\t<!-- Zones de clic invisibles, attachées directement à l'avion : elles doublent celles des cales, qui sont attachées aux jambes du train -->\n\t\t<Component ID=\"ZONES_CALES\">\n"
    for cle, *_, titre in ROUES:
        for quoi, v, vu, mot in (("RETIRER", 0, "(A:COVER ON:0, Bool) (A:SIM ON GROUND, Bool) and (A:GEAR POSITION:0, percent) 99 &gt; and", "retirer"), ("POSER", 1, "(A:COVER ON:0, Bool) ! (A:SIM ON GROUND, Bool) and (A:GROUND VELOCITY, knots) 0.5 &lt; and", "poser")):
            n = "CALES_%s_%s" % (cle, quoi)
            x += ("\t\t\t<UseTemplate Name=\"ASOBO_GT_Component_Visibility_Template\">\n\t\t\t\t<NODE_ID>%s</NODE_ID>\n\t\t\t\t<COMPONENT_ID>VISIBILITE_ZONE_%s</COMPONENT_ID>\n\t\t\t\t<VISIBILITY_CODE>%s</VISIBILITY_CODE>\n\t\t\t</UseTemplate>\n" % (n, n, vu)
                  + "\t\t\t<UseTemplate Name=\"ASOBO_CT_Simple_Interaction_Template\">\n\t\t\t\t<IN_BASE_NAME>%s</IN_BASE_NAME>\n\t\t\t\t<IE_NAME>ZONE_%s</IE_NAME>\n\t\t\t\t<ON_EVENT>%d (&gt;A:COVER ON:0, Bool) %d 0 (&gt;K:2:COVER_SET)</ON_EVENT>\n\t\t\t\t<SaveParameters ID=\"Interaction_Parameters\">\n\t\t\t\t\t<TOOLTIPS_TITLE>'%s : %s'</TOOLTIPS_TITLE>\n\t\t\t\t\t<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>\n\t\t\t\t</SaveParameters>\n\t\t\t\t<IE_TOOLTIP_DESCRIPTION_ID>@TT_Package.ACTION.TOGGLE</IE_TOOLTIP_DESCRIPTION_ID>\n\t\t\t\t<NO_TOOLTIP_VALUE/>\n\t\t\t</UseTemplate>\n" % (n, n, v, v, titre, mot))
    x += "\t\t</Component>\n\t</CompileBehaviors>\n</ModelInfo>\n"; open(os.path.join(D, "TBM960_CALES_ZONES.xml"), "w", encoding="utf-8", newline="\n").write(x)
    from xml.etree import ElementTree as ET
    ET.fromstring(x.encode("utf-8")); print("TBM960_CALES_ZONES : 6 zones, %d octets ; centres (m) : %s" % (len(bins), [[round((a["min"][k] + a["max"][k]) / 2, 2) for k in range(3)] for a in accs if "min" in a]))


if __name__ == "__main__": ecrit(sys.argv[1])

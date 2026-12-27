# -*- coding: utf-8 -*-
"""ciel.py : le ciel de pavillon commun au poste et a la cabine (refonte/commun/details.py, fonction ciel(), carreau raccordable de 64 mm), cuit dans la carte de relief au lieu d'etre pose en carreau repete.
    python ciel.py                 -> ciel_hauteur.png (16 bits) et ciel_hauteur.json, et compare la normale obtenue a TBM960_DETAIL_CIEL_NORM.png
Dans Blender : import ciel; ciel.installe(MA)   -> finition "ciel_poste" (teinte, rugosite, force du grain de CABINE_PLAFOND), utilisable par toute zone du poste.
Teinte, rugosite, variations et crasse : `zp_sable` de refonte/cabine_parois ; force .8 : DETAILS["CIEL"] de fuselage/jeux_fus.py."""
import json, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); PNG = os.path.join(ICI, "ciel_hauteur.png"); JS = os.path.join(ICI, "ciel_hauteur.json"); COMMUN = os.path.join(ICI, "..", "..", "..", "..", "refonte", "commun")
NOM, TEINTE, RUG, FORCE = "ciel_poste", (205, 193, 173), .58, .8


def ecrit():
    sys.dont_write_bytecode = True; sys.path.insert(0, COMMUN); import details as DT; from PIL import Image
    c, h = DT.ciel(); n = np.round((c.normale(h) * .5 + .5) * 255).astype(int); v = np.asarray(Image.open(os.path.join(COMMUN, "details", "TBM960_DETAIL_CIEL_NORM.png")).convert("RGB")).astype(int); e = np.abs(n - v)
    a, b = float(h.min()), float(h.max()); Image.fromarray(np.round((h - a) / (b - a) * 65535).astype(np.uint16)).save(PNG); json.dump(dict(cote_mm=c.L, relief_mm=b - a, force=FORCE), open(JS, "w")); p = np.degrees(np.arccos(np.clip(c.normale(h * FORCE)[..., 2], 0, 1)))
    print("carreau %.0f mm, relief %.4f mm ; ecart avec la normale commune : %d niveau(x) au plus ; pente moyenne avec la force %.1f : %.2f degres, 99 %% %.2f" % (c.L, b - a, e.max(), FORCE, p.mean(), np.percentile(p, 99)))


def installe(MA):
    """Ajoute le genre de grain "ciel" et la finition, sans toucher a la bibliotheque commune."""
    import bpy
    if NOM in MA.F: return
    j = json.load(open(JS)); vieux = MA.grain

    def grain(A, genre, p, h):
        if genre != "ciel": return vieux(A, genre, p, h)
        m = A.N("ShaderNodeMapping"); m.vector_type = "POINT"; m.inputs["Scale"].default_value = (1000 / p,) * 3; A.L(A.tc, m.inputs["Vector"]); t = A.N("ShaderNodeTexImage"); t.image = MA.image(PNG, False); t.projection = "BOX"; t.projection_blend = .15; t.interpolation = "Cubic"; t.extension = "REPEAT"; A.L(m.outputs[0], t.inputs["Vector"]); return t.outputs["Color"], None
    MA.grain = grain; MA.ajoute(NOM, TEINTE, RUG, 0, .02, .04, ((149, 139, 124), 0), .08, ("ciel", j["cote_mm"], j["relief_mm"] * j["force"]), "ciel de pavillon en suedine, le meme que la cabine")
    if not isinstance(getattr(bpy.app, "version", None), tuple): return          # hors de Blender (verif.py) : pas de noeuds a essayer
    m = bpy.data.materials.new("essai_ciel"); MA.noeuds(m, MA.F[NOM], "cuisson"); bpy.data.materials.remove(m)          # une faute dans les noeuds se voit tout de suite, pas apres dix minutes


if __name__ == "__main__": ecrit()

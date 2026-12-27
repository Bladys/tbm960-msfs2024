# -*- coding: utf-8 -*-
"""tapis.py : la moquette commune a la cabine et au poste (refonte/commun/matieres.py, fonction moquette(), carreau raccordable de 192 mm), cuite dans les cartes d'une zone au lieu d'etre posee en carreau repete.
    python tapis.py                 -> tapis_hauteur.png (16 bits) et tapis_hauteur.json ; compare la normale obtenue a TBM960_MOQUETTE_NORM.png
Dans Blender : import tapis; tapis.installe(MA)   -> finition "moquette_commune" : teinte, touffes et rugosite de la cabine. Il lui faut au moins 4 pixels par mm (touffes de 1,6 mm)."""
import json, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); PNG = os.path.join(ICI, "tapis_hauteur.png"); JS = os.path.join(ICI, "tapis_hauteur.json"); COMMUN = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", "refonte", "commun")); COUL = os.path.join(COMMUN, "matieres", "TBM960_MOQUETTE_ALBD.png")
NOM, RUG, LIBELLE = "moquette_commune", .94, "moquette rase, la meme que la cabine"


def ecrit():
    sys.dont_write_bytecode = True; sys.path.insert(0, COMMUN); import matieres as MC; from PIL import Image
    c, h, col, rug, _, _ = MC.moquette(); a, b = float(h.min()), float(h.max()); n = np.round((c.normale(h) * .5 + .5) * 255).astype(int); v = np.asarray(Image.open(os.path.join(COMMUN, "matieres", "TBM960_MOQUETTE_NORM.png")).convert("RGB")).astype(int); im = np.asarray(Image.open(COUL).convert("RGB")).astype(np.float64) / 255; m = np.where(im <= .04045, im / 12.92, ((im + .055) / 1.055) ** 2.4).mean((0, 1)); s = np.where(m < .0031308, m * 12.92, 1.055 * m ** (1 / 2.4) - .055) * 255
    Image.fromarray(np.round((h - a) / (b - a) * 65535).astype(np.uint16)).save(PNG); json.dump(dict(cote_mm=c.L, relief_mm=b - a, moyenne_lineaire=m.tolist(), moyenne_srvb=[int(round(x)) for x in s], rugosite=float(rug.mean())), open(JS, "w")); print("carreau %.0f mm, relief %.3f mm ; ecart avec la normale commune : %d niveau(x) au plus ; teinte moyenne sRVB %s ; rugosite %.2f" % (c.L, b - a, np.abs(n - v).max(), np.round(s).astype(int).tolist(), rug.mean()))


def installe(MA):
    """ajoute le genre de grain "tapis" et la finition, sans toucher a la bibliotheque commune"""
    if NOM in MA.F: return
    j = json.load(open(JS)); vieux = MA.grain

    def grain(A, genre, p, h):
        if genre != "tapis": return vieux(A, genre, p, h)
        m = A.N("ShaderNodeMapping"); m.vector_type = "POINT"; m.inputs["Scale"].default_value = (1000 / p,) * 3; A.L(A.tc, m.inputs["Vector"]); R = []
        for f, s in ((PNG, False), (COUL, True)): t = A.N("ShaderNodeTexImage"); t.image = MA.image(f, s); t.projection = "BOX"; t.projection_blend = .15; t.interpolation = "Cubic" if not s else "Linear"; t.extension = "REPEAT"; A.L(m.outputs[0], t.inputs["Vector"]); R.append(t.outputs["Color"])
        k = A.N("ShaderNodeVectorMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = tuple(1 / x for x in j["moyenne_lineaire"]); A.L(R[1], k.inputs[0]); return R[0], k.outputs[0]                    # couleur de l'image, rapportee a sa moyenne
    MA.grain = grain; MA.ajoute(NOM, j["moyenne_srvb"], RUG, 0, .03, .02, (tuple(min(235, x + 20) for x in j["moyenne_srvb"]), .05), .22, ("tapis", j["cote_mm"], j["relief_mm"]), LIBELLE)


if __name__ == "__main__": ecrit()

# -*- coding: utf-8 -*-
"""Protege les fiches de texture (<image>.png.xml) pendant un export.
L'exportateur officiel reecrit toute fiche qui differe de la sienne : il efface les reglages de qualite des peintures et des grains fins. Ces fichiers sont partages, par liens, entre les dossiers d'essai.
Meme methode que src/fuselage/exporter_fus.py : les fiches deja la sont remises telles quelles, SUR PLACE, meme si l'export s'arrete sur une erreur. Une fiche qui n'existait pas encore reste celle de l'exportateur.
    import fiches_textures
    with fiches_textures.garde(PROJET): ... export ...
Le meme fichier est dans refonte/avion/src et dans refonte/atelier/commun : les garder identiques (assemblage.sh le controle)."""
import contextlib, glob, os


def fiches(projet):
    """fiches a proteger : celles des dossiers texture et texture.* du projet, et celles des images ouvertes dans Blender, ou qu'elles soient"""
    L = set(glob.glob(os.path.join(projet, "texture*", "*.png.xml")))
    try:
        import bpy
        L |= {os.path.normpath(bpy.path.abspath(i.filepath)) + ".xml" for i in bpy.data.images if i.filepath}
    except ImportError: pass
    return sorted({os.path.normcase(os.path.abspath(p)): p for p in L if os.path.exists(p)}.values())


@contextlib.contextmanager
def garde(projet):
    F = {p: open(p, "rb").read() for p in fiches(projet)}
    try: yield F
    finally:
        remises = []
        for p, b in F.items():
            if not os.path.exists(p): open(p, "wb").write(b); remises.append(p); continue
            with open(p, "r+b") as h:
                if h.read() != b: h.seek(0); h.write(b); h.truncate(); remises.append(p)
        print("fiches de texture : %d gardees, %d remises apres l'exportateur %s" % (len(F), len(remises), sorted({os.path.basename(p)[:-8] for p in remises})), flush=True)

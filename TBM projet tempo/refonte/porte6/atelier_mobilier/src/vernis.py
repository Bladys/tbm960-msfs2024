# -*- coding: utf-8 -*-
"""Vernis des peintures (25/12/2026) : ajoute la couche brillante de MSFS 2024 aux matieres peintes, dans les modeles deja exportes (.gltf du projet).
    python vernis.py <dossier du projet ou des modeles> [ote]

Extension officielle ASOBO_material_clear_coat_v2 (schema : C:/MSFS 2024 SDK/Schemas/ASOBO_material_clear_coat_v2).
clearcoatInverseRoughness = true : la rugosite de l'image COMP (celle que la livree remplace) devient celle du vernis ; la couche de couleur dessous prend clearcoatBaseRoughness.
Un avion MSFS 2024 du commerce regle ainsi ses peaux peintes, sans image de vernis : l'image « obligatoire » du schema ne l'est donc que sans ce reglage.
Une matiere vernie garde tout le reste (images, pluie, grain). Les gommes et boudins de la meme planche restent mats : leur rugosite est dans COMP.
A lancer apres l'export et avant la compilation ; relancer ne change rien ; `ote` retire le vernis."""
import glob, json, os, sys

EXT = "ASOBO_material_clear_coat_v2"
REGLAGE = dict(clearcoatInverseRoughness=True, clearcoatBaseRoughness=.5)
PEINTES = ("TBM960_FUSELAGE_AV", "TBM960_FUSELAGE_MI", "TBM960_FUSELAGE_AR", "TBM960_EMPENNAGE", "TBM960_CAPOT", "TBM960_AILE", "TBM960_VOILURE")      # noms exacts des matieres ; leurs copies a grain fin portent un suffixe
SUFFIXES = ("_FIN", "_DETAIL")


def peinte(nom):
    return nom in PEINTES or any(nom.startswith(p + s) for p in PEINTES for s in SUFFIXES)


def pose_un(chemin, ote=False):
    """rend le nombre de matieres vernies du fichier ; ne l'ecrit que s'il change"""
    t = open(chemin, encoding="utf-8").read(); g = json.loads(t); n = change = 0
    for m in g.get("materials", []):
        if not peinte(m.get("name", "")): continue
        e = m.setdefault("extensions", {}); n += 1
        if ote: change += e.pop(EXT, None) is not None
        elif e.get(EXT) != REGLAGE: e[EXT] = dict(REGLAGE); change += 1
    if change:
        u = [x for x in g.get("extensionsUsed", []) if x != EXT] + ([] if ote or not n else [EXT]); g["extensionsUsed"] = u
        d = chemin + ".tmp"; open(d, "w", encoding="utf-8", newline="\n").write(json.dumps(g, ensure_ascii=False, separators=(",", ":"))); json.load(open(d, encoding="utf-8")); os.replace(d, chemin)
    return n, change


def pose(dossier, ote=False):
    F = sorted(glob.glob(os.path.join(dossier, "**", "*.gltf"), recursive=True)); T = {}
    for f in F:
        n, c = pose_un(f, ote)
        if n: T[os.path.basename(f)] = (n, c)
    print("vernis %s : %d fichiers sur %d, %d matieres, %d changees" % ("ote" if ote else "pose", len(T), len(F), sum(n for n, _ in T.values()), sum(c for _, c in T.values()))); return T


if __name__ == "__main__":
    pose(sys.argv[1], "ote" in sys.argv[2:])

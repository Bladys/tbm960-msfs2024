# -*- coding: utf-8 -*-
"""Force du grain fin (25/12/2026) : l'exporteur officiel 8.4.1 n'ecrit jamais detailNormalTexture.scale, le jeu prendrait donc 1 partout.
    python grain_force.py <dossier du projet ou des modeles> [verifie]
Remet, dans chaque modele deja exporte (.gltf), la force choisie dans fuselage/jeux_fus.py (table DETAILS), retrouvee par le nom de l'image du grain.
A lancer apres l'export et avant la compilation ; relancer ne change rien. `verifie` ne fait que lire et rend une erreur si une force manque."""
import glob, importlib.util, json, os, sys

EXT = "ASOBO_material_detail_map"; ICI = os.path.dirname(os.path.abspath(__file__))


POSTE = {"TBM960_DETAIL_CASQUETTE_NORM.PNG": 1.0}          # grains qui n'existent que dans le poste (zone coque) : meme force que le cuir


def forces():
    s = importlib.util.spec_from_file_location("jeux_fus_pour_grain", os.path.join(ICI, "fuselage", "jeux_fus.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return {**{f.upper(): float(v) for f, v in m.DETAILS.values()}, **POSTE}


def image(g, x):
    T = g["textures"][x["index"]]; s = T.get("source", next((e["source"] for e in T.get("extensions", {}).values() if "source" in e), None)); return os.path.basename(g["images"][s]["uri"]).upper()


def un(chemin, F, ecrit):
    """rend (matieres a grain, a changer, images inconnues)"""
    g = json.loads(open(chemin, encoding="utf-8").read()); n = change = 0; inconnues = set()
    for m in g.get("materials", []):
        e = m.get("extensions", {}).get(EXT) or {}; d = e.get("detailNormalTexture")
        if not d: continue
        n += 1; nom = image(g, d)
        if nom not in F: inconnues.add(nom); continue
        if abs(d.get("scale", 1e9) - F[nom]) > 1e-6: d["scale"] = F[nom]; change += 1
    if change and ecrit: t = chemin + ".tmp"; open(t, "w", encoding="utf-8", newline="\n").write(json.dumps(g, ensure_ascii=False, separators=(",", ":"))); json.load(open(t, encoding="utf-8")); os.replace(t, chemin)
    return n, change, inconnues


def pose(dossier, ecrit=True):
    F = forces(); L = sorted(glob.glob(os.path.join(dossier, "**", "*.gltf"), recursive=True)); r = {f: un(f, F, ecrit) for f in L}; a = {f: v for f, v in r.items() if v[0]}
    inc = sorted(set().union(*(v[2] for v in r.values()))) if r else []; print("force du grain %s : %d modeles a grain sur %d, %d matieres, %d %s%s" % ("remise" if ecrit else "controlee", len(a), len(L), sum(v[0] for v in a.values()), sum(v[1] for v in a.values()), "changees" if ecrit else "a changer", " ; images inconnues : " + ", ".join(inc) if inc else "")); return sum(v[1] for v in a.values()), inc


if __name__ == "__main__":
    v = "verifie" in sys.argv[2:]; c, i = pose(sys.argv[1], not v)
    if i or (v and c): raise SystemExit(1)

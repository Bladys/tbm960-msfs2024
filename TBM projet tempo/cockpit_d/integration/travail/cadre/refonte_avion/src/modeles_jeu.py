# -*- coding: utf-8 -*-
"""Modeles envoyes au jeu : copies de <projet>\\model auxquelles on ajoute les volumes de collision, qui empechent le personnage a pied de traverser l'avion (demande du 23/12/2026).
Les modeles de <projet>\\model restent sans volumes : l'allegement, le visionneur et les fichiers Blender en dependent. Les copies sont dans <projet>\\model_jeu ; paquet.py les prend a la place des originaux.
Volumes : collisions\\volumes.py. Insertion et controle avant / apres : collisions\\ajoute.py.
python modeles_jeu.py <projet>        refait les copies si un modele ou le code a change (20 s environ)"""
import hashlib, json, os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "collisions")]
import volumes as vol, ajoute

dossier = lambda projet: os.path.join(projet, "model_jeu")


def source(projet, f):
    """fichier a mettre dans le paquet : la copie avec volumes si elle existe, sinon l'original"""
    p = os.path.join(dossier(projet), f); return p if os.path.exists(p) else os.path.join(projet, "model", f)


def fichiers(projet, m):
    d = os.path.join(projet, "model"); return [os.path.join(d, f) for f in sorted(os.listdir(d)) if re.fullmatch(re.escape(m) + r"(_LOD\d+\.(gltf|bin)|\.xml)", f)]


def empreinte(projet):
    h = hashlib.md5()
    for p in [os.path.join(ICI, "collisions", f) for f in ("volumes.py", "ajoute.py")] + [p for m in vol.CONNUS for p in fichiers(projet, m)]:
        h.update(os.path.basename(p).encode()); h.update(open(p, "rb").read())
    return h.hexdigest()


def compte(projet):
    """{fichier glTF de model_jeu: nombre de volumes}"""
    d = dossier(projet); return {f: sum(n["name"].startswith("TBM960_COL_") for n in json.load(open(os.path.join(d, f), encoding="utf-8"))["nodes"]) for f in sorted(os.listdir(d)) if f.endswith(".gltf")} if os.path.isdir(d) else {}


def a_jour(projet):
    f = os.path.join(dossier(projet), "empreinte.txt"); return os.path.exists(f) and open(f).read().strip() == empreinte(projet)


def tout(projet):
    if a_jour(projet): return "volumes de collision : deja a jour"
    d = dossier(projet); os.makedirs(d, exist_ok=True); vol.MODELES = os.path.join(projet, "model"); vol.SUR.clear(); vol.PANNEAUX.clear(); n = 0; f_ = os.path.join(d, "empreinte.txt")
    if os.path.exists(f_): os.remove(f_)
    for f in os.listdir(d): os.remove(os.path.join(d, f))
    for m in vol.CONNUS:
        noms = set()
        for p in fichiers(projet, m):
            if p.endswith(".gltf"): b = ajoute.ajoute_collisions(p, os.path.join(d, os.path.basename(p)), m); noms |= {v["nom"] for v in b["volumes"]}; n += len(b["volumes"])
        x = os.path.join(projet, "model", m + ".xml")
        if os.path.exists(x): ajoute.ajoute_affichage(x, os.path.join(d, m + ".xml"), m, sorted(noms))
    open(f_, "w").write(empreinte(projet)); return "volumes de collision : %d poses dans %d modeles" % (n, len(compte(projet)))


if __name__ == "__main__": print(tout(os.path.abspath(sys.argv[1]))); print(compte(os.path.abspath(sys.argv[1])))

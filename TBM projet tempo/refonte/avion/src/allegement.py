# -*- coding: utf-8 -*-
"""Moteur et helice livres au jeu : on ne garde que ce qui peut se voir (demande du 23/12/2026). Le modele complet reste dans les fichiers Blender et dans le visionneur.
Les modeles alleges sont dans TBM projet tempo\\allege\\modeles ; empreintes.json y associe a chacun l'empreinte du modele complet dont il vient.
paquet.py appelle pose() avant chaque copie : un export refait a l'identique est de nouveau allege ; un export different est signale, il faut alors refaire l'allegement (elaguer.py puis verifie_ecrit.py).
python allegement.py <dossier model>"""
import hashlib, json, os, shutil, sys

ICI = os.path.dirname(os.path.abspath(__file__)); DOSSIER = os.environ.get("ALLEGE") or os.path.normpath(os.path.join(ICI, "..", "..", "allege", "modeles"))


def empreinte(p):
    """somme de controle du .gltf et de son .bin"""
    h = hashlib.md5()
    for q in (p, p[:-5] + ".bin"): h.update(open(q, "rb").read())
    return h.hexdigest()


def pose(dossier):
    """rend {modele: etat} ; etat = "pose", "deja allege" ou "A REFAIRE : ..." """
    f = os.path.join(DOSSIER, "empreintes.json")
    if not os.path.exists(f): return {}
    R = {}
    for nom, d in sorted(json.load(open(f, encoding="utf-8")).items()):
        p = os.path.join(dossier, nom + ".gltf"); s = os.path.join(DOSSIER, nom + ".gltf"); assert empreinte(s) == d["allege"], "modele allege abime : " + nom; e = empreinte(p)
        if e == d["allege"]: R[nom] = "deja allege"
        elif e == d["complet"]:
            for x in (".bin", ".gltf"): shutil.copyfile(os.path.join(DOSSIER, nom + x), os.path.join(dossier, nom + x) + ".neuf"); os.replace(os.path.join(dossier, nom + x) + ".neuf", os.path.join(dossier, nom + x))
            R[nom] = "pose"
        else: R[nom] = "A REFAIRE : ce modele a ete exporte de nouveau et differe de celui qui a ete allege"
    return R


if __name__ == "__main__":
    for n, e in pose(sys.argv[1]).items(): print("%-24s %s" % (n, e))

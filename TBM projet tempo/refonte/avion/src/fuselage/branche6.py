# -*- coding: utf-8 -*-
"""Interieur du 26/12/2026 (peau interieure unique, refonte/porte6) : branche les pieces neuves dans les modules du fuselage. Interrupteur : TBM_INTERIEUR6=0 rend l'ancien interieur."""
import os, sys
SRC6 = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"; ACTIF = os.environ.get("TBM_INTERIEUR6", "1") != "0"
if ACTIF and SRC6 not in sys.path: sys.path.insert(1, SRC6)


def sans(decors, noms, partis=()):
    return [d for d in decors if d["sur"] not in noms and d["nom"] not in partis]


def jette(L):
    """retire de Blender les objets des pieces remplacees : sinon la piece neuve du meme nom s'appellerait NOM.001"""
    import bpy
    for d in L:
        o = d.get("p")
        if isinstance(o, bpy.types.Object): bpy.data.objects.remove(o)


def porte(PO, anciennes):
    """porte pilote : garnitures et postes (pieces6_porte), tranche, cadre et penes (pieces6_mecanisme) ; le reste de l'ancien module est garde"""
    import pieces6_mecanisme as ME, pieces6_porte as P6
    L = anciennes(); vieux = list(PO.DECORS); lignes, feux = list(PO.LIGNES), list(PO.FEUX); ote = set(P6.REMPLACE) | set(ME.REMPLACE)
    manque = ote - {d["nom"] for d in L}; assert not manque, manque
    jette([d for d in L if d["nom"] in ote]); L = [d for d in L if d["nom"] not in ote]; A, B = P6.pieces(), ME.pieces(); neufs = list(P6.DECORS) + list(ME.DECORS); noms = [d["nom"] for d in L + A + B]
    assert len(noms) == len(set(noms)), sorted(n for n in set(noms) if noms.count(n) > 1)
    PO.DECORS[:] = sans(vieux, ote, {d["nom"] for d in neufs}) + neufs; PO.LIGNES[:] = lignes + list(P6.LIGNES) + list(ME.LIGNES); PO.FEUX[:] = feux + list(P6.FEUX) + list(ME.FEUX)
    return L + A + B


def vitrage(VI, L):
    import pieces6_cabine as C, pieces6_porte as P6
    L = P6.retire_vitrage([d for d in C.retire("vitrage", L, VI.DECORS) if d["nom"] != "ISSUE_GARNITURE_BORD"])
    for d in L:
        if d["nom"] in ("VITRE_PB_CADRE_INT", "VITRE_PB_MONTANT_INT"): d["densite"] = .15          # retires a l'integration (la coque du poste a les siens) : ces grands anneaux prenaient la place des parois dans l'image
    return L          # ce bord depassait de 1 a 13 mm devant la garniture neuve de l'issue (controle 3)


def parois(CP):
    import pieces6_cabine as C
    L = C.pieces(); CP.DECORS[:], CP.LIGNES[:], CP.FEUX[:] = C.DECORS, C.LIGNES, C.FEUX
    return L


def meubles(CM, anciennes):
    import pieces6_cabine as C
    C.cale_meubles(CM); L = anciennes(); return C.retire("cabine_meubles", L, CM.DECORS)


def escalier(L):
    import pieces6_porte as P6
    return P6.habille_marchepied(L)

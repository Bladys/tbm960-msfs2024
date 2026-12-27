# -*- coding: utf-8 -*-
F = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/CAHIER.md"; t = open(F, encoding="utf-8").read()
def r(a, b):
    global t; assert t.count(a) == 1, (t.count(a), a[:70]); t = t.replace(a, b)
r("Les seuils de distance actuels restent bons.", "Les seuils de distance actuels restent bons.\nPar nœud, visé : ENTOURAGE_EQUIPEMENTS 58 000 et _2 15 000 ; ENTOURAGE_GAINES 52 000 ; ENTOURAGE_STRUCTURE 58 000 et _2 8 000 ; MOTEUR_ARRIERE 19 000 ; MOTEUR_FAISCEAUX 16 000 ; MOTEUR_GENERATEUR 12 000 ; MOTEUR_AVANT 1 000 ; MOTEUR_OUVERTURES 18 000 ; MOTEUR_PUITS 15 000 ; bouchon et arbre 1 400. Garder moins de 65 000 sommets par maillage, limite déjà posée dans `exporter_moteur.py`.")
r("| pied à 3,9 in de tout | la visser sur un support |", "| pied sans appui, à 3,9 in du capot | la visser sur un support |")
r("Corrige déjà tout ce qui manque ou noircit.", "À faire d'abord : cette étape rend les pièces perdues et ôte le noir sans rien remodeler.")
open(F, "w", encoding="utf-8", newline="\n").write(t); print(t.count("\n"), "lignes")

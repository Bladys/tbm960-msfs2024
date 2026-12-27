# -*- coding: utf-8 -*-
"""lieux.py : d'ou part l'integration et ou elle ecrit. Lu par integre.py, controle.py et tous les outils.

  TBM960_COPIE (rien)    copie d'essai, tiree de l'avion 0.7.0 : integration/projet, integration/essai, integration/travail, integration/journaux
  TBM960_COPIE=final     integration finale, tiree de refonte/avion/projet : tout est dans integration/final ; la copie d'essai n'est jamais touchee
  TBM960_AVION=<projet>  un autre avion de depart

L'export du poste (integration/travail/jeu) est le meme pour les deux.
Le fuselage de la refonte est coupe en quatre modeles (refonte/avion/src/decoupe.py) : COUPE le dit, MODELES donne les noms, DOSSIER le module de chacun."""
import os
OUTILS = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); MOI = os.path.dirname(OUTILS); D = os.path.dirname(MOI); T = os.path.dirname(D)
COPIE = os.environ.get("TBM960_COPIE", "").strip(); RACINE = MOI + ("/" + COPIE if COPIE else "")
AVION = os.environ.get("TBM960_AVION", "").replace("\\", "/").rstrip("/") or T + ("/refonte/avion/projet" if COPIE else "/avion/projet")
SRC_AVION = T + ("/refonte/avion/src" if "/refonte/" in AVION else "/avion/src")
DST, ESSAI, TRAVAIL, JOURNAUX, JEU = RACINE + "/projet", RACINE + "/essai", RACINE + "/travail", RACINE + "/journaux", MOI + "/travail/jeu"
NOM = "TBM960_COCKPIT"
DOSSIER = dict(TBM960_FUSELAGE="TBM960_Fuselage", TBM960_EMPENNAGE="TBM960_Empennage", TBM960_PORTES="TBM960_Portes", TBM960_CABINE="TBM960_Cabine")
COUPE = os.path.exists(AVION + "/model/TBM960_CABINE_LOD0.gltf")
MODELES = tuple(DOSSIER) if COUPE else ("TBM960_FUSELAGE",)
MODELES_PORTE = "TBM960_PORTES" if COUPE else "TBM960_FUSELAGE"          # modele qui porte la porte pilote et son cadre
MODELES_CABINE = "TBM960_CABINE" if COUPE else "TBM960_FUSELAGE"         # modele qui porte l'interieur
VUS_DU_POSTE = [m.replace("TBM960_", "") for m in MODELES if m != "TBM960_EMPENNAGE"]      # pour croquis, restes, tablette, degage


if __name__ == "__main__": print("avion de depart : %s\nfuselage : %s\ncopie : %s" % (AVION, ", ".join(MODELES), DST))

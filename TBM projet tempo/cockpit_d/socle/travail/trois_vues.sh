cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"; PY="../../venv/Scripts/python.exe"
$PY -X utf8 facettes_jeu.py zones=coque,plafond n=24 > travail/facettes.log 2>&1
$PY -X utf8 croquis.py images/fac_gauche.png mode=gris montre=facettes cap=-42 site=2 champ=75 taille=1100x700
$PY -X utf8 croquis.py images/fac_droite.png mode=gris montre=facettes cap=48 site=2 champ=75 taille=1100x700
$PY -X utf8 croquis.py images/fac_haut.png mode=gris montre=facettes cap=5 site=42 champ=85 taille=1100x700
$PY -X utf8 croquis.py images/gris_gauche.png mode=gris cap=-42 site=2 champ=75 taille=1100x700
$PY -X utf8 croquis.py images/gris_droite.png mode=gris cap=48 site=2 champ=75 taille=1100x700
echo fini

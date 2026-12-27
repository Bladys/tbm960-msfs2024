cd "/h/TBM 980/TBM 960/TBM projet tempo/tablette/src"; PY=../../venv/Scripts/python.exe
$PY -X utf8 -B fabrique_tablette.py ../travail/essai_b ../travail/place_b.json 0
$PY -X utf8 -B fabrique_tablette.py ../travail/essai_c ../travail/place_c.json 0
$PY -X utf8 -B voir_place.py ../travail/essai_b/model b PILOTE_VFR,REGARD_GAUCHE_AVANT
$PY -X utf8 -B voir_place.py ../travail/essai_c/model c PILOTE_VFR,REGARD_GAUCHE_AVANT
date +%H:%M:%S

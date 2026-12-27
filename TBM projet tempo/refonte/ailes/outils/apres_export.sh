# controles de l'essai 5 une fois l'export fini : sans Blender, puis les vues du juge et les vues de dos (un Blender a la fois)
cd "/h/TBM 980/TBM 960/TBM projet tempo/refonte"; . env.sh; J=essais/ailes5/journaux
until [ -s $J/chaine_export.log ]; do sleep 30; done
export FAMILLE=aile LIMITE=3600
"$PY" -X utf8 -B atelier/commun/verifier_famille.py essais/ailes5/projet/model > ailes/mesures/t5_verifier.txt 2>&1
"$PY" -X utf8 -B ailes/outils/compare_export.py essais/ailes/projet/model essais/ailes5/projet/model > ailes/mesures/t5_compare.txt 2>&1
"$PY" -X utf8 -B ailes/outils/tri_planches.py essais/ailes/projet/model essais/ailes5/projet/model > ailes/mesures/t5_tri_planches.txt 2>&1
bl "$R/ailes/outils/dos_t5.py" > $J/dos.log 2>&1
bl "$R/ailes/outils/vues_juge2.py" > $J/juge2.log 2>&1
"$PY" -X utf8 -B ailes/outils/jours.py essais/ailes5/projet/model > ailes/mesures/t5_jours.txt 2>&1
echo FINI > $J/apres_export.fini

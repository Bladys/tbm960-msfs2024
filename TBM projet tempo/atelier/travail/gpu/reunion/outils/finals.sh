# finals.sh : rendus finals 1600/96 dans rendus/ ; deux rendus a la fois
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
B="$TR/reunion/ens0.blend"; R="$TR/reunion/rendus"; J="$TR/reunion/rendus_journaux"; mkdir -p "$R" "$J"; L="$TR/reunion/lignes.blend"; AV="$FD/references/avion.blend"
r() { n=$1; shift; bl "$CO/voir.py" "$B" "$R" nom=$n taille=1600 ech=96 "$@" > "$J/$n.txt" 2>&1; }
serie1() {
  r 01_avant_gauche_cable_range centre=2,28.5,-22 dir=.62,.20,1 large=96 avec=$L
  r 03_porte_ouverte centre=0,29,-40 dir=.75,.30,.9 large=104 avec=$L etat=porte:1
  r 05_arriere_gauche centre=0,29,-40 dir=.8,.30,-.85 large=104 avec=$L
  r 07_avant_droit centre=0,29,-40 dir=-.75,.30,.9 large=104 avec=$L etat=cable:1
  r 09_sortie_et_crochets centre=0,27,0 dir=.42,.32,1 large=36 avec=$L etat=cable:1
  r 11_fiche_dans_la_prise centre=-128,29,-50.5 dir=1,-.12,.75 large=34 avec=$AV etat=cable:1
}
serie2() {
  bl "$TR/pupitre/voir_a.py" "$B" "$R" cam="$TR/pupitre/refs/camera_A_0.805.json" nom=02_angle_de_la_planche_A taille=1600 ech=96 etat=cable:1 avec=$L > "$J/02.txt" 2>&1
  r 04_interieur centre=8,40,-34 dir=1,.15,.05 large=66 avec=$L etat=porte:1
  r 06_arriere_droit centre=0,29,-40 dir=-.8,.30,-.85 large=104 avec=$L etat=cable:1
  r 08_pupitre_en_service centre=0,44,-4 dir=.12,.35,1 large=30 avec=$L etat=cable:1,selecteur:1,marche:1
  r 10_branche_sur_l_avion centre=-55,22,-40 dir=.55,.40,.9 large=200 avec=$L,$AV etat=cable:1,selecteur:1
  r 12_flanc_gauche_droit_de_face centre=0,31,-39 dir=1,0,0 large=104 ortho=1 ratio=.66 avec=$L
}
serie1 & serie2 & wait

#!/bin/bash
# images livrees de l'avion complet. usage : images_finales.sh nez|train|avion1|avion2|avion3|avion4|avion5|avion6|avion7   (une etape par appel ; journal dans avion/journaux)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"
A="$SP/avion"; J="$W/avion/projet"; S="$W/avion/images_livrees"; mkdir -p "$A/images_livrees/avion" "$A/images_nez" "$A/images_train"; E=$1; L="$A/journaux/images_$E.log"
case $E in
  nez) bash "$SP/nez3/b.sh" 900 --python "$W/avion/src/rendre.py" -- "$J" "$W/avion/images_nez" "${2:--}" 1920 128 > "$L" 2>&1;;
  train) bash "$SP/nez3/b.sh" 900 --python "$W/avion/src/rendre_train.py" -- "$J" "$W/avion/images_train" "${2:-t01_gauche,t02_droite,t03_face,t04_phare,t05_compas,t06_roue,t07_fourche,t08_puits,t09_mecanisme,t10_mouvement,t11_rentre}" 1920 128 > "$L" 2>&1;;      # train seul, sans avec=
  train_nez) bash "$SP/nez3/b.sh" 900 --python "$W/avion/src/rendre_train.py" -- "$J" "$W/avion/images_train" "${2:-n01_nez_et_train,n02_face,n03_profil,n04_droite,n05_train_rentre,n06_manoeuvre}" 1920 128 avec=TBM960_HELICE.blend@4/18,TBM960_MOTEUR.blend > "$L" 2>&1;;
  avion1) V=a01_avion,a02_profil_gauche,a03_profil_droit,a04_arriere,a05_dessus,a06_tout_ouvert,a07_porte_cabine,a08_porte_pilote;;
  avion2) V=a09_coffre_prise_de_parc,a10_pare_brise,a11_empennage,a12_antennes,a13_ventre_train_sorti,a14_ventre_train_rentre,a15_hublots;;
  avion3) V=a16_carenage_aile,a17_train_avant,a18_moteur,a19_issue_de_secours,a20_porte_oxygene,a21_nez,a22_en_vol;;
  avion4) V=a26_groupe_de_parc,a27_pupitre_du_groupe,a28_interieur_du_groupe,a29_prise_branchee,a30_cales_de_roue;;
  avion5) V=a31_aile_dessus,a32_aile_dessous,a33_volets_sortis,a34_mecanisme_volet,a35_train_principal;;
  avion6) V=a36_logement_du_train,a37_aileron_deporteur,a38_bout_aile,a39_radar_bord_attaque;;
  avion7) V=a23_livree_noire,a24_livree_noire_arriere,a25_livree_noire_derive,a40_tout_ouvert_noir; PLUS=livree=texture.NOIR_INTEGRAL;;
esac
case $E in avion?) bash "$SP/nez3/b.sh" 900 --python "$W/avion/src/rendre_avion.py" -- "$J" "$S/avion" "${2:-$V}" 1920 128 $PLUS > "$L" 2>&1;; esac
grep -E "^RENDU|Error|Traceback|PLEINE|DEPASSE" "$L" | cut -c1-160

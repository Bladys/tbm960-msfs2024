cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
export LIMITE=2400
O="$R/empennage_equipements/juge"; B="$R/essais/juge_empennage_equipements/projet/TBM960_FUSELAGE.blend"
v() { echo "$O/$1.png;$2;$3;$4"; }
bl "$R/outils/regarde.py" "$B" "$O/g01_queue_3m_g.png" centre=0,35,-345 dir=.75,.2,-.65 large=177 focale=24 taille=2048x1366 passes=32 "contexte=$J/TBM960_FUSELAGE.blend" remplace=empennage,equipements photos=hf_queue,kt_queue,pg_queue,dh_queue,oe_toit,us_arriere large_photo=2048 \
 "vue02=$(v g02_queue_3m_d 0,35,-345 -.75,.2,-.65 72)" "vue03=$(v g03_emplanture_d_dessous -5,20,-362 -1,-.35,-.35 14)" "vue04=$(v g04_emplanture_g_dessus 5,25,-370 .6,.8,-.5 14)" \
 "vue05=$(v g05_tab_prof_g_dessous 42,23,-389 .35,-1,-.45 12)" "vue06=$(v g06_tab_prof_d_dessous -42,23,-389 -.35,-1,-.45 12)" "vue07=$(v g07_bout_prof_g_arr 93,30,-378 .4,.8,-.5 18)" "vue08=$(v g08_bout_plan_d_av -93,29,-364 -.4,-.2,1 14)" \
 "vue09=$(v g09_dir_tab_droite 0,40,-374 -1,.05,-.15 18)" "vue10=$(v g10_trappe_elt -15,18,-305.5 -1,.15,0 9)" "vue11=$(v g11_plaques_g 8.5,15,-351.5 1,.05,.02 7)" "vue12=$(v g12_quille_ouies_g 6,-6,-318 1,-.35,-.25 30)" \
 "vue13=$(v g13_haut_derive_arr 0,97,-386 .5,.2,-1 26)" "vue14=$(v g14_feu_arr 0,20,-402 .3,.15,-1 7)" "vue15=$(v g15_statique_d -15,7.3,-312 -1,.1,.1 6)" "vue16=$(v g16_antennes_nav 5,73.5,-356 1,.45,.25 14)" \
 "vue17=$(v g17_dessus_arriere 0,30,-350 0,1,.0001 215)" "vue18=$(v g18_dessus_toit 0,36,-200 0,1,.0001 130)" "vue19=$(v g19_cone_g 0,18,-386 1,.25,-.35 40)" "vue20=$(v g20_cone_joint_d 0,19,-367 -1,.15,0 16)" \
 "vue21=$(v g21_com1_ventre 0,-28,-242 1,-.2,.1 14)" "vue22=$(v g22_com2_pied 0,35,-229 1,.45,.3 9)" "vue23=$(v g23_grille -15.5,-5,-285 -1,-.1,.15 15)" "vue24=$(v g24_gps_xpdr 0,37,-156 .6,1,.5 16)" \
 "vue25=$(v g25_marker_ventre -20,-21,-82 -.7,-.6,.3 18)" "vue26=$(v g26_dessous 0,-24,-180 0,-1,.0001 230)"

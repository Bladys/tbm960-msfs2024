# serie finale, memes angles que images/avant :  bash apres.sh A|B|C [dossier d'images, defaut apres]
#   A : les six images de la video portes ouvertes ; B : 846, les neuf vues libres ; C : mouvement (k = 0 a 1), porte et barre
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; D=${2:-apres}; I="$R/barre_capot/images/$D"; IP="$RP/barre_capot/images/$D"; T_="refonte/barre_capot/outils/tour.sh"; export LIMITE=${LIMITE:-3000} PASSES=${PASSES:-32} LP=${LP:-1300}; mkdir -p "$IP/k"
case $1 in
A) bash $T_ $D capot_g:1,capot_d:1 854,865d,865g,874,877,934;;
B) bash $T_ $D capot_g:.486 846
   bash $T_ $D capot_g:1,capot_d:1 - centre=20.8,10.3,-69.6 dir=1.0,.10,.75 large=9 "vue2=$I/bouche_d.png;-20.8,10.3,-69.6;-1.0,.10,.75;9" "vue3=$I/pied_930_6.png;20.8,11.5,-69.8;.75,.35,1.0;13" "vue4=$I/barre_930_7.png;24,20,-68;.25,-.10,1.0;40" \
     "vue5=$I/porte_g_dedans.png;27,28,-55;.10,-.95,.35;60" "vue6=$I/porte_d_dedans.png;-27,28,-55;-.10,-.95,.35;60" "vue7=$I/bati_g.png;14,4,-56;1,.30,.30;44" "vue8=$I/bati_d.png;-14,4,-56;-1,.30,.30;44" "vue9=$I/chape_haut.png;30,29.5,-68;-.2,-.55,1.0;14"
   mv "$IP/x.png" "$IP/bouche_g.png";;
C) for k in ${KS:-0 .02 .05 .1 .25 .5 .75 .95 1}; do bash $T_ $D/k capot_g:$k - ${CAM:-centre=21,14,-55 dir=1,.22,.62 large=74} taille=1000x800; n=$(echo "$k" | sed 's/^\./0./;s/\./,/'); mv "$IP/k/x.png" "$IP/k/k_$n${SUF}.png"; done;;
esac

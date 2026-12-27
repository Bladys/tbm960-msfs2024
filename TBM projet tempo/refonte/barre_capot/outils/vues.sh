# vues obligatoires de la zone barre_capot :  bash vues.sh <fichier maitre> <dossier d'images> [taille des photos] [passes]
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$1"; D="$2"; L="${3:-1200}"; P="${4:-32}"; mkdir -p "$(echo "$D" | sed 's#^C:#/c#; s#^H:#/h#')"
bl "$R/outils/regarde.py" "$F" "$D/x.png" video=854,865d,865g,874,877,846,934 etat=capot_g:1,capot_d:1 large_photo=$L passes=$P \
  "vue1=$D/bouche_g.png;20.8,10.3,-69.6;1.0,.10,.75;9" "vue2=$D/bouche_d.png;-20.8,10.3,-69.6;-1.0,.10,.75;9" \
  "vue3=$D/pied_930_6.png;20.8,11.5,-69.8;.75,.35,1.0;13" "vue4=$D/barre_930_7.png;24,20,-68;.25,-.10,1.0;40" \
  "vue5=$D/porte_g_dedans.png;27,28,-55;.10,-.95,.35;60" "vue6=$D/porte_d_dedans.png;-27,28,-55;-.10,-.95,.35;60" \
  "vue7=$D/bati_g.png;14,4,-56;1,.30,.30;44" "vue8=$D/bati_d.png;-14,4,-56;-1,.30,.30;44" \
  "vue9=$D/chape_haut.png;30,29.5,-68;-.2,-.55,1.0;14"

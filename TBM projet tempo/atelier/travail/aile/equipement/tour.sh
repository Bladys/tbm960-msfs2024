# un tour de comparaison : quatre rendus depuis les caméras calées, mêlés aux photos ; tour.sh <blend> [suffixe] [ech]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
B="$1"; S="${2:-t}"; E="${3:-24}"; V="$TR/equipement/vues"; I="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos"; W="${4:-hegm eb554 n694 a980}"; L=""
case "$W" in *hegm*) L="$L,hegm:3000:1150:1500:1300:1500:hegm_$S";; esac
case "$W" in *eb554*) L="$L,eb554:1290:1110:640:270:1920:eb554_$S";; esac
case "$W" in *n694*) L="$L,n694:2680:1890:540:330:1620:n694_$S";; esac
case "$W" in *a980*) L="$L,a980:3140:640:420:210:1680:a980_$S";; esac
bl "$TR/equipement/photo.py" "$B" "$V" ech=$E "cams=${L#,}" | grep -i "error\|Traceback" 
case "$W" in *hegm*) "$PY" "$TR/equipement/mele.py" "$I/TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg" "$V/cam_hegm_$S.png" "$V/mele_hegm_$S.jpg" 3000 1150 1500 1300;; esac
case "$W" in *eb554*) "$PY" "$TR/equipement/mele.py" "$TR/equipement/ref/eb554_recale.png" "$V/cam_eb554_$S.png" "$V/mele_eb554_$S.jpg" 0 0 2560 1080;; esac
case "$W" in *n694*) "$PY" "$TR/equipement/mele.py" "$I/TBM900_N694PB_air_to_air_2015-07-21.jpg" "$V/cam_n694_$S.png" "$V/mele_n694_$S.jpg" 2680 1890 540 330;; esac
case "$W" in *a980*) "$PY" "$TR/equipement/mele.py" "$I/TBM980_AOPA_260115-3_air_dessus_avant_droite_4000.jpg" "$V/cam_a980_$S.png" "$V/mele_a980_$S.jpg" 3140 640 420 210;; esac

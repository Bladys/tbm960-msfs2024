cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
F="$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend"
bl "$R/escalier_coffre/juge/pick.py" "$F" x.png etat=soute:1 "contexte=$J/TBM960_FUSELAGE.blend" "remplace=escalier,coffre" "vues=14,7,-89|.8,-.2,.6|14|24|875,300;508,250;1140,235;1235,270/25,8,-88|.9,-.3,.35|10|30|555,645;690,665;550,700;690,515;90,650/6,7,-83|1,-.55,.12|24|24|515,395;915,420;985,695;1000,790;830,10/8,-1,-84|1,.18,0|30|24|903,220;897,300;60,235;455,215;890,470/16,-9,-77|.8,.55,-.55|16|24|95,810;80,300" 2>&1 | grep -E "PICK|Error|Trace"

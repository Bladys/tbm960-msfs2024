# toutes les vues d'un tour, en trois passes de Blender : bash tour.sh <prefixe dans images/> [passes : abc]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; export LIMITE=2400
cd "/h/TBM 980/TBM 960/TBM projet tempo"; T_=$1; Q=${2:-abc}; F_=${3:-$R/essais/cabine_meubles/projet/TBM960_FUSELAGE.blend}; SO="$R/cabine_meubles/images/$T_"; mkdir -p "refonte/cabine_meubles/images/$T_"; L='lampes=0,31,-185,14;0,31,-215,14;0,31,-245,14'; C="contexte=$J/TBM960_FUSELAGE.blend"; V="$R/cabine_meubles/src/regarde_m.py"
case $Q in *a*) bl "$V" "$F_" "$SO/a" cams=table,gros,volet,niche,aile,aile_ar,bout_po,bras_av,arriere,avant,assis,sol,couture,ecran,ass_devant,ass_gauche,ass_table,ass_haut passes=40 expo=.5 "$L" "$C" 2>&1 | grep -E "image|Error|Traceback|rror" ;; esac
case $Q in *b*) bl "$V" "$F_" "$SO/b" cams=debout,seuil,porte,loin8,loin10,loin13 calees=p02av,p02ar,p06,p07,p21d,p21g etat=cabine:1 passes=40 expo=.5 "$L" "$C" 2>&1 | grep -E "image|Error|Traceback|rror" ;; esac
case $Q in *c*) bl "$V" "$F_" "$SO/c" cams=rang_d,rang_g,soute_b,soute_d,ancre,prise,meuble,table sans=CABINE_SIEGES,CABINE_PIEDS,CABINE_CEINTURES,CABINE_ACCOUDOIRS_SIEGES,CABINE_SURPIQURES passes=40 expo=.5 "$L" "$C" 2>&1 | grep -E "image|Error|Traceback|rror" ;; esac
echo "tour fini $(date +%H:%M:%S)"; cd "/h/TBM 980/TBM 960"

# une image de chaque choix du joueur : paroi basse sombre, tablettes en bois sombre, tablettes en bois clair (dossiers d'essai a part, l'avion commun n'est pas touche)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; export LIMITE=2400
cd "/h/TBM 980/TBM 960/TBM projet tempo"; L='lampes=0,31,-185,14;0,31,-215,14;0,31,-245,14'; C="contexte=$J/TBM960_FUSELAGE.blend"; V="$R/cabine_meubles/src/regarde_m.py"; SO="$R/cabine_meubles/images/choix"; mkdir -p refonte/cabine_meubles/images/choix
un() { export TBM_PAROI_BASSE=$1 TBM_TABLETTES=$2; z=cabine_meubles_choix_$1_$2; bash refonte/cabine_meubles/essai.sh ${4:-1024} dcurpf $z; cd "/h/TBM 980/TBM 960/TBM projet tempo"; bl "$V" "$R/essais/$z/projet/TBM960_FUSELAGE.blend" "$SO/$1_$2" cams=${3:-table,assis} passes=40 expo=.5 "$L" "$C" 2>&1 | grep -E "image|Error|Traceback"; }
until [ -e refonte/cabine_meubles/journaux/PRET_CHOIX ]; do sleep 10; done          # signal : version definitive installee
un sombre bois_clair; un claire bois_sombre
echo "choix finis $(date +%H:%M:%S)"; cd "/h/TBM 980/TBM 960"

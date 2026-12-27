# vues de controle de la zone. usage : bash refonte/ailes/outils/vues_ailes.sh <fichier .blend> <dossier de sortie> [lot : repos | volet | pres | debout | tout] [taille] [ech]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/atelier/env.sh" aile
B="$1"; D="$2"; L="${3:-tout}"; T_="${4:-1300}"; E_="${5:-32}"; export LIMITE=1500; mkdir -p "$D"; AV="avec=$FD/references/avion.blend"
v() { bl "$R/ailes/outils/voir_z.py" "$B" "$D" taille=$T_ ech=$E_ "$@"; }
case $L in repos|tout) v vues=DESSUS,DESSOUS,AV,AR,PHOTO,PHOTO_BAS,BOUT,FEUX,AILERON "$AV";; esac
case $L in volet|tout) v vues=VOLET,VOLET_HAUT,RAIL_I,RAIL_C,RAIL_E,AILERON_BAS etat=volet:1,aileron:10 "$AV";; esac
if [ $L = pres ] || [ $L = tout ]; then
  v centre=171.3,-3,-134 dir=.35,.25,1 large=16 nom=p_boudin_joint
  v centre=176,-6,-128 dir=.75,.12,1 large=26 nom=p_radar
  v centre=94,-9,-154 dir=.25,-1,.2 large=16 nom=p_trappe
  v centre=113,-14,-176 dir=.75,-.45,-1 large=16 nom=p_rail etat=volet:1
  v centre=199.5,-4,-172 dir=-.35,-.75,-1 large=14 nom=p_art_aileron etat=volet:1,aileron:10
  v centre=150,-9,-172 dir=.2,-.9,-.65 large=34 nom=p_fente
  v centre=172,0,-168 dir=.1,.9,-.55 large=34 nom=p_spoiler
  v centre=228,0,-180 dir=.4,.75,-1 large=26 nom=p_meches
fi
if [ $L = debout ] || [ $L = tout ]; then                                          # oeil d'un joueur debout (1,70 m au-dessus du sol, y = 13,5 in) ou accroupi ; focale 24 comme dans le jeu
  v centre=244,3,-140 dir=6,10.5,85 large=128 focale=24 nom=d_bout ratio=.62 "$AV"
  v centre=113,-8,-185 dir=12,21.5,-88 large=137 focale=24 nom=d_volet ratio=.62 etat=volet:1 "$AV"
  v centre=118,-12,-160 dir=42,-20,55 large=108 focale=24 nom=d_sous ratio=.62 "$AV"
fi
echo "FIN vues $L $(date +%H:%M:%S)"

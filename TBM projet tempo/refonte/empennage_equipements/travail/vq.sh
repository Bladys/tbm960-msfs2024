# vues de forme des equipements, sans Blender :  vq.sh <fichier.npz> <prefixe> <noms,separes> [modes]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; Q="$R/empennage_equipements"
declare -A V
V[com2]="0,38.5,-232;1,.35,.55;17"; V[com2_pied]="0,34.6,-227.5;.8,.6,.75;7"; V[xpdr]="0,38,-150.6;.9,.45,.5;7"; V[gps]="1.77,36.6,-162;.6,1,.5;7"; V[tas]="0,36.6,-188;.8,.7,.6;8"; V[irid]="0,34.8,-213.3;.7,.9,.5;6"; V[elt]="-8,37.5,-284;-.9,.35,.5;19"; V[elt_pied]="-7.6,32.2,-280;-.8,.8,.5;7"
V[com3]="0,-29.5,-109;.9,-.35,.4;18"; V[com1]="0,-28,-242;1,-.35,.5;20"; V[marker]="-20.3,-21.3,-82;-.9,-.7,.35;13"; V[ra]="0,-26.6,-138.8;.35,-1,.3;6"; V[ailette]="17.8,-24,-112;.9,-.5,.4;11"
V[grille]="-16,-5,-285;-1,-.1,.35;15"; V[grille_p]="-16,-4.5,-288;-1,.05,.9;5"; V[stat]="14.8,7.4,-312;1,.25,.3;3.0"; V[elt_t]="-16,18,-305.5;-1,.2,.2;9"; V[ram]="-7.2,17.6,-90.6;-.3,1,.35;4"; V[plaque]="8.4,14.6,-351.5;1,.1,-.2;5.5"
A=""; for n in $(echo "$3" | tr , ' '); do A="$A/$n:${V[$n]}"; done
"$PY" -X utf8 -B "$Q/travail/rayures.py" "$1" "$2" x taille=${TAILLE:-760x560} cols=${COLS:-3} modes=${4:-gris,maille} ${EXTRA} "vue=${A#/}"

# construit l'essai partiel, controle, rend, compare ; s'arrete si la construction echoue
. /c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/karman/env.sh
export KARMAN_CHOIX="${CHOIX-COIN,OXY,PURGE,CLOISON,AR_G,AR_D,SEUIL}"; cd "/h/TBM 980/TBM 960"
fait ${MODS-peau,porte_cabine,karman} kx || { rm -f $SP/fuselage/travail/karman/vues/b1.jpg $SP/fuselage/travail/karman/vues/cx2.jpg; exit 1; }
controle kx 2>&1 | tail -4

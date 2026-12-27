# Le moteur, son entourage et le capot du TBM 960, de la geometrie au modele du jeu, en une commande.
# usage : bash "/h/TBM 980/TBM 960/TBM projet tempo/refonte/outils/moteur_final.sh" <dossier de sortie> [lettres] [depuis=etape] [jusqua=etape]
#   dossier de sortie : chemin complet, ou nom d'un dossier de refonte/essais ; il recoit travail/ (moteur1.blend, cartes cuites), projet/ (texture/, model/, TBM960_MOTEUR.blend), journaux/ (un journal par etape) et bilan.txt (duree et resultat de chaque etape)
#   lettres : planches a cuire et a peindre, MNIKWG par defaut (M moteur, N entourage, I dedans du capot, K capot, W feuille gaufree, G tamis) ; les autres viennent de refonte/avion/projet/texture
#   etapes, dans l'ordre : etiquettes construit cuit peint finit exporte controle
# Reprise : relancer la meme commande saute ce qui est fini et a jour ; une etape est refaite si celle d'avant l'a ete, ou si un de ses scripts a change. depuis=peint refait a partir de la. ATLAS=2048 devant la commande : essai plus rapide, planches deux fois plus petites.
# BLENDERS=1 devant la commande : un seul Blender a la fois, meme pour la cuisson (PC partage, ou moins de 8 Go libres).
# Ne touche ni a refonte/avion/projet, ni a refonte/avion/travail_m. Deux Blender au plus.
SCRATCH_="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
. "$SCRATCH_/refonte/env.sh"
[ -n "$1" ] || { echo "usage : moteur_final.sh <dossier de sortie> [lettres] [depuis=etape] [jusqua=etape]"; exit 2; }
case "$1" in [A-Za-z]:*|/*) F="$(cygpath -m "$1")";; *) F="$R/essais/$1";; esac; shift
LETTRES=MNIKWG; DEPUIS=; JUSQUA=controle
for a in "$@"; do case "$a" in depuis=*) DEPUIS="${a#depuis=}";; jusqua=*) JUSQUA="${a#jusqua=}";; *) LETTRES="$a";; esac; done
export ATLAS=${ATLAS:-4096} FACES=1 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 AVION_COMPLET=1; unset SEULS
FP="$(cygpath -u "$F")"; mkdir -p "$FP/travail" "$FP/projet/texture" "$FP/projet/model" "$FP/journaux" "$FP/etapes"; B="$FP/bilan.txt"; ECHEC=0; REFAIT=0; TT0=$(date +%s)
declare -A NOM=([M]=MOTEUR [N]=ALENTOUR [I]=CAPOT_INT [K]=CAPOT [W]=GAUFRE [G]=TAMIS)
ETAPES="etiquettes construit cuit peint finit exporte controle"
[ -z "$DEPUIS" ] || { suite=0; for e in $ETAPES; do [ "$e" = "$DEPUIS" ] && suite=1; [ $suite = 1 ] && rm -f "$FP/etapes/$e"*; done; }
dit() { echo "$(date +%H:%M:%S) $*" | tee -a "$B"; }
duree() { printf "%d min %02d s" $(($1 / 60)) $(($1 % 60)); }
occupe_() { local p="/h/TBM 980/TBM 960/TBM projet tempo/refonte" a=0; [ -e "$p/PAUSE_JEU" ] && return 0; read -r a 2>/dev/null < "$p/ATTENTE"; [ "$a" = 1 ]; }
pause_() { occupe_ 2>/dev/null && dit "   PC occupe (essai dans le jeu, ou file d'attente : refonte/PAUSE_JEU, refonte/ATTENTE) : j'attends, le calcul part tout seul"; while occupe_ 2>/dev/null; do sleep $((2 + RANDOM % 4)); done; return 0; }
memoire() { pause_; for i in $(seq 90); do l=$(powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)" | tr -d '\r'); [ "${l:-9999}" -ge 4000 ] && return; [ $i = 1 ] && dit "   moins de 4 Go libres ($l Mo) : j'attends"; sleep 10; done; }
blender_() { local j="$1"; shift; memoire; timeout "${LIMITE:-5400}" "$B52" $O --python "$1" -- "${@:2}" < /dev/null > "$j" 2>&1; local c=$?; if grep -q -E "^Traceback|^AssertionError|Error: Python" "$j"; then c=9; fi; return $c; }
# a_faire <etape> <scripts...> : vrai si l'etape n'a pas ete faite, si une etape precedente vient d'etre refaite, ou si un de ses scripts est plus recent
a_faire() { local m="$FP/etapes/$1"; shift; [ $REFAIT = 1 ] && return 0; [ -f "$m" ] || return 0; for s in "$@"; do [ "$s" -nt "$m" ] && return 0; done; return 1; }
fini() { local e="$1" t="$2" c="$3"; if [ "$c" = 0 ]; then echo "$t" > "$FP/etapes/$e"; dit "$e : fait en $(duree $t)"; else dit "$e : ECHEC (code $c) apres $(duree $t) ; journal : $F/journaux/$e*.log"; tail -5 "$FP/journaux/$e"*.log | cut -c1-240 | tee -a "$B"; dit "arret. Corriger, puis relancer la meme commande : elle reprendra ici."; exit 1; fi; REFAIT=1; }
saute() { dit "$1 : deja fait ($(duree $(cat "$FP/etapes/$1"))), a jour"; }
stop_() { [ "$1" = "$JUSQUA" ] && { dit "arret demande apres $1, $(duree $(($(date +%s) - TT0))) en tout"; exit $ECHEC; }; return 0; }
SP_="$(cygpath -u "$S")"; COMMUNS="$SP_/geo.py $SP_/formes.py $SP_/atlas.py"
dit "=== moteur_final : $F, planches $LETTRES en $ATLAS"

e=etiquettes; t=$(date +%s); if a_faire $e "$SP_/decors.py"; then "$PY" -X utf8 -B "$S/decors.py" "$F/travail" > "$FP/journaux/$e.log" 2>&1; fini $e $(($(date +%s) - t)) $?; else saute $e; fi; stop_ $e

e=construit; t=$(date +%s); if a_faire $e $COMMUNS "$SP_"/pieces_{moteur,alentour,bati,capot}.py "$SP_"/{articulations,construire_moteur,coques_moteur,faces_moteur,rangement_moteur,cotes_moteur,bombe_ventre,sommets}.py; then
    rm -f "$FP"/etapes/{cuit,peint,finit,exporte,controle}*      # un nouveau rangement rend toutes les cartes cuites caduques
    blender_ "$FP/journaux/$e.log" "$S/construire_moteur.py" "$F/travail"; c=$?; grep -E "^planche|^faces vues|^coques ouvertes|^triangles" "$FP/journaux/$e.log" | cut -c1-230 | tee -a "$B"; fini $e $(($(date +%s) - t)) $c; else saute $e; fi; stop_ $e

e=cuit; t=$(date +%s); L=$(echo "$LETTRES" | tr -cd MNIK); C=""
for l in $(echo "$L" | grep -o .); do a_faire cuit_$l "$SP_"/{cuire_moteur,matieres_moteur,finitions}.py && C="$C $l" || dit "cuit $l : deja fait ($(duree $(cat "$FP/etapes/cuit_$l"))), a jour"; done
if [ -n "$C" ] && [ "${BLENDERS:-2}" = 1 ]; then      # BLENDERS=1 : toutes les planches dans un seul Blender, quand le PC est partage
    l=$(echo "$C" | tr -d ' '); blender_ "$FP/journaux/cuit.log" "$S/cuire_moteur.py" "$F/travail" $l; c=$?; grep -q "cuisson finie" "$FP/journaux/cuit.log" || c=8; [ $c = 0 ] && for k in $C; do echo $(($(date +%s) - t)) > "$FP/etapes/cuit_$k"; done; fini $e $(($(date +%s) - t)) $c
elif [ -n "$C" ]; then      # deux planches a la fois
    une() { local l=$1 t=$(date +%s); blender_ "$FP/journaux/cuit_$l.log" "$S/cuire_moteur.py" "$F/travail" $l; local c=$?; grep -q "cuisson finie" "$FP/journaux/cuit_$l.log" || c=8; t=$(($(date +%s) - t)); [ $c = 0 ] && echo $t > "$FP/etapes/cuit_$l"; dit "   planche $l ${NOM[$l]} : $([ $c = 0 ] && echo cuite || echo "ECHEC code $c") en $(duree $t)"; return $c; }
    pids=(); c=0; for l in $C; do while [ $(jobs -rp | wc -l) -ge 2 ]; do sleep 2; done; une $l & pids+=($!); sleep 4; done; for p in "${pids[@]}"; do wait $p || c=8; done; fini $e $(($(date +%s) - t)) $c
else [ -f "$FP/etapes/$e" ] || echo 0 > "$FP/etapes/$e"; fi; stop_ $e

for l in M N I K; do [ -f "$FP/etapes/cuit_$l" ] || { dit "ATTENTION : planche ${NOM[$l]} jamais cuite dans ce dossier, celle de refonte/avion/projet est reprise alors que son rangement est different : essai seulement"; ECHEC=4; }; done
"$PY" -X utf8 -B - "$A/projet/texture" "$F/projet/texture" "$LETTRES" <<'PY'
import os, sys, shutil
a, b, L = sys.argv[1:]; N = dict(M="MOTEUR", N="ALENTOUR", I="CAPOT_INT", K="CAPOT", W="GAUFRE", G="TAMIS")
for l, n in N.items():
    if l in L: continue
    for f in ("TBM960_%s_%s.png%s" % (n, s, x) for s in ("ALBD", "COMP", "NORM") for x in ("", ".xml")):
        if os.path.exists(os.path.join(a, f)) and not os.path.exists(os.path.join(b, f)): shutil.copy2(os.path.join(a, f), os.path.join(b, f))
PY
pause_; e=peint; t=$(date +%s); c=0; if a_faire $e "$SP_/peindre_moteur.py"; then
    pids=(); for l in $(echo "$LETTRES" | grep -o .); do while [ $(jobs -rp | wc -l) -ge 2 ]; do sleep 1; done; ( "$PY" -X utf8 -B "$S/peindre_moteur.py" "$F/travail" "$F/projet/texture" $l > "$FP/journaux/peint_$l.log" 2>&1 ) & pids+=($!); done; for p in "${pids[@]}"; do wait $p || c=7; done
    grep -h -E "ombre :|crasse|chaleur" "$FP"/journaux/peint_*.log | cut -c1-200 | tee -a "$B"; fini $e $(($(date +%s) - t)) $c; else saute $e; fi; stop_ $e

e=finit; t=$(date +%s); if a_faire $e "$SP_"/{finaliser_moteur,msfs,presentation}.py; then blender_ "$FP/journaux/$e.log" "$S/finaliser_moteur.py" "$F/travail" "$F/projet"; fini $e $(($(date +%s) - t)) $?; else saute $e; fi; stop_ $e

e=exporte; t=$(date +%s); if a_faire $e "$SP_"/{exporter_moteur,niveaux_moteur,reduction,sommets,coque_lointaine,comportements,noeuds_effets}.py; then blender_ "$FP/journaux/$e.log" "$S/exporter_moteur.py" "$F/projet"; c=$?; grep -q "export termine" "$FP/journaux/$e.log" || c=8; "$PY" -X utf8 -B "$S/noeuds_effets.py" "$F/projet/model" >> "$FP/journaux/$e.log" 2>&1 || c=8; grep -E "LOD[0-9] :|seuil |piece nouvelle|n'existent plus" "$FP/journaux/$e.log" | cut -c1-200 | tee -a "$B"; fini $e $(($(date +%s) - t)) $c; else saute $e; fi; stop_ $e

# controles : tous sont lances, meme si l'un echoue ; le code de sortie dit s'il en reste un de rouge
t=$(date +%s); K="$FP/journaux"; : > "$K/controle.log"
verdict() { local c=$1; shift; if [ "$c" = 0 ]; then dit "   controle $* : bon"; else dit "   controle $* : A REGARDER (code $c)"; ECHEC=3; fi; }
"$PY" -X utf8 -B "$R/outils/controle_moteur.py" "$F/projet" "$F/journaux/controle_pieces.json" > "$K/controle_pieces.log" 2>&1; c=$?; tail -12 "$K/controle_pieces.log" | cut -c1-200 | tee -a "$B"; verdict $c "pieces effacees"
blender_ "$K/controle_trous.log" "$R/outils/trous_moteur.py" "$F/travail" 40 "$F/journaux/controle_trous.json"; c=$?; grep -E "pixels|trous :" "$K/controle_trous.log" | cut -c1-200 | tee -a "$B"; verdict $c "trous laisses par les faces retirees"
"$PY" -X utf8 -B "$R/outils/niveaux_vus.py" "$F/projet/model" "$F/journaux/controle_niveaux.json" images="$F/journaux/niveaux" > "$K/controle_niveaux.log" 2>&1; c=$?; tail -13 "$K/controle_niveaux.log" | cut -c1-200 | tee -a "$B"; verdict $c "trous dans les niveaux de distance"
"$PY" -X utf8 -B "$R/outils/compare_modeles.py" "$A/reference_model" "$F/projet/model" TBM960_MOTEUR TBM960_CAPOT libres=TIRANT_G,TIRANT_D,TIGE_G,TIGE_D > "$K/controle_noms.log" 2>&1; c=$?; tail -15 "$K/controle_noms.log" | cut -c1-200 | tee -a "$B"; verdict $c "noms, animations, durees"
"$PY" -X utf8 -B "$S/verifier_export_moteur.py" "$F/projet/model" > "$K/controle_export.log" 2>&1; c=$?; grep -E "NON|FAUX|ECHEC|Traceback|Error" "$K/controle_export.log" | cut -c1-220 | tail -12 | tee -a "$B"; verdict $c "niveaux, articulations, maillages"
"$PY" -X utf8 -B "$R/outils/bilan_moteur.py" "$F/projet/model" "$F/projet/texture" "$F/journaux/bilan_planches.json" "$(basename "$F")" > "$K/controle_planches.log" 2>&1; c=$?; tail -14 "$K/controle_planches.log" | cut -c1-230 | tee -a "$B"; verdict $c "planches et ombres"
echo $(($(date +%s) - t)) > "$FP/etapes/controle"; dit "controle : $(duree $(($(date +%s) - t)))"
dit "=== fini en $(duree $(($(date +%s) - TT0))), code $ECHEC. Modeles : $F/projet/model ; textures : $F/projet/texture"; exit $ECHEC

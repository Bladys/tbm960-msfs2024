#!/bin/bash
# tout.sh : TOUTE la lumiere enregistree de l'interieur (poste + fuselage), a lancer par le coordinateur APRES la reunion (montage.sh puis reunion.sh) et apres les recuissons de zones des equipes casquette et console.
#   bash refonte/retours_copie6/lumiere/tout.sh            fait ce qui manque, puis s'arrete avant la pose dans l'avion (rien n'est pose, compile ni installe)
#   ... etat      dit ce qui est fait, perime ou a faire, sans rien lancer        ... sec    montre les commandes, sans rien lancer
#   ... refait=5  refait l'etape 5 et toutes celles qui suivent                    ... jusqua=5   s'arrete apres l'etape 5
# Sauvegarde : chaque etape copie d'abord ce qu'elle va ecraser dans lumiere/avant_tout/<date>/<etape>.
#   ... pose      SEULEMENT apres : pose, livree, chapitres 5 et 6, export des zones, integration (suite3.sh puis console/suite.sh export), puis controle des 36 vues
# Reprise : une etape reussie laisse faits/<n> avec l'empreinte de ses sources (dates et tailles) ; une source changee, ou une etape refaite avant elle, la rend perimee.
# Ordre avec console/suite.sh : l'etape 3 l'appelle (lumiere de planche_centre et console, en deux cuissons). Ne jamais passer socle/ensemble.py sur ces deux zones apres elle. « suite.sh cuit » (formes de la console) se lance AVANT tout.sh ; « suite.sh export » est appele par « pose ».
cd "/h/TBM 980/TBM 960/TBM projet tempo" || exit 1
T="H:/TBM 980/TBM 960/TBM projet tempo"; L=refonte/retours_copie6/lumiere; M=refonte/porte6/montage; FM="$T/$M/fus"; EF=refonte/porte6/src/ensemble_fus.py; SFU=refonte/avion/src/fuselage; EN=cockpit_d/socle/ensemble.py; PYV=venv/Scripts/python.exe; RL=refonte/porte6/src/raccord_lumiere.py; CC=cockpit_d/zones/coque/sortie/texture/CKP_COQUE_COMP.png; GA=$L/avant_tout/$(date +%m%d_%H%M%S); F=$L/faits; JX=$L/journaux/tout; LUM="$T/$M/ensemble_fus"; mkdir -p "$F" "$JX"
AS="bash refonte/outils/assemblage.sh base=refonte/porte6/montage lettres=CGSTDP"; MODE=tout; REFAIT=99; JUSQUA=99; LETTRES="${LETTRES:-C P G S T}"
for a in "$@"; do case "$a" in etat|sec|pose|tout) MODE=$a;; refait=*) REFAIT=${a#*=};; jusqua=*) JUSQUA=${a#*=};; *) sed -n 2,10p "$0"; exit 1;; esac; done
NOMS=([1]="inventaire et ecrans de l'interieur (semis6, ecrans6)" [2]="cuisson des planches $LETTRES a 4096" [3]="lumiere de planche_centre et console (console/suite.sh)" [4]="lumiere des cinq autres zones du poste" [5]="lumiere des pieces du fuselage (C P G)" [6]="peinture (assemblage 1.5)" [7]="raccord des joints, puis lumiere posee dans les cartes C P G" [8]="finition, export du fuselage, controle (1.6 1.7 1.8)")
MIN=([1]=1 [2]=30 [3]=3 [4]=3 [5]=3 [6]=10 [7]=2 [8]=15)
BAS="$(ls cockpit_d/zones/*/sortie/*_bas.blend)"
sources() { case $1 in 1) echo $M/fus/fus1.blend $M/semis6.py $M/semis6_entieres.json $EF;; 2) echo $M/fus/fus1.blend $SFU/cuire_fus.py $SFU/cuisson.py $SFU/lisse_ao.py $M/semis6_entieres.json refonte/porte6/cuissons.sh;; 3) echo $M/ecrans6.npz $EN $BAS refonte/retours_copie6/console/lumiere_mobiles.py;; 4) echo $M/ecrans6.npz $EN $BAS;; 5) echo $M/fus/fus1.blend $M/semis6_entieres.json $EN $EF $BAS;; 6) echo $M/fus/*_ao.png $M/fus/*_couleur.png $SFU/peindre_fus.py;; 7) echo $M/ensemble_fus/fus_?.npz cockpit_d/socle/ensemble/planche_c*.json $EF $RL $CC;; 8) echo $M/fus/fus1.blend $SFU/finaliser_fus.py $SFU/exporter_fus.py;; esac; }
avant() { case $1 in 3|4|5) echo 1;; 6) echo 2;; 7) echo 3 4 5 6;; 8) echo 6 7;; esac; }      # etapes dont celle-ci depend
empreinte() { stat -c '%n %s %Y' $(sources $1) 2>/dev/null | md5sum | cut -c1-32; }
lettre_bonne() { [ -s "$F/2_$1" ] && [ "$(head -1 "$F/2_$1")" = "$(empreinte 2)" ]; }      # une planche deja cuite avec les sources actuelles
bon() { local l; [ $1 != 2 ] || for l in $LETTRES; do lettre_bonne $l || return 1; done; [ $1 -lt $REFAIT ] && [ -s "$F/$1" ] && [ "$(head -1 "$F/$1")" = "$(empreinte $1)" ] || return 1; local d; for d in $(avant $1); do [ "$F/$d" -nt "$F/$1" ] && return 1; done; [ $1 != 7 ] || posee; }
posee() { "$PYV" -X utf8 -B - "$M" <<'P'
import sys, json, hashlib, os
m = sys.argv[1]; n = m + "/ensemble_fus/brut/note.json"
if not os.path.exists(n): sys.exit(1)
d = json.load(open(n)); t = m + "/fus/projet/texture/"; sys.exit(0 if len(d) == 3 and all(hashlib.md5(open(t + k, "rb").read()).hexdigest() == v for k, v in d.items()) else 1)
P
}
jeu() { tasklist | grep -qi flightsim && { echo "SIMULATEUR OUVERT : je ne lance rien. Relancer la meme commande une fois le jeu ferme, les etapes faites sont gardees."; exit 9; }; return 0; }
memoire() { local k v x; while read -r k v x; do [ "$k" = MemFree: ] && { [ $((v / 1024)) -ge 3000 ] || { echo "moins de 3 Go de memoire libre ($((v / 1024)) Mo) : fermer ce qui peut l'etre, puis relancer"; exit 8; }; }; done < /proc/meminfo; return 0; }
garde() { local d="$GA/$1" x; shift; for x in "$@"; do [ -e "$x" ] || continue; mkdir -p "$d"; cp -rp "$x" "$d/" || rate sauvegarde "copie de $x impossible, rien n'est ecrase"; done; [ -d "$d" ] && echo "         sauvegarde : $d"; return 0; }      # ce qu'une etape va ecraser (les *_position.npy se refont a l'identique depuis fus1.blend : pas gardes)
rate() { echo "ECHEC  etape $1 : $2"; exit 1; }
fait() {
  case $1 in
  1) garde 1 $M/semis6.npz $M/semis6.json $M/ecrans6.npz; LIMITE=600 bash $L/bl_gpu.sh "$JX/1a.txt" "$T/$M/semis6.py" && grep -q "^PIECE" "$JX/1a.txt" || rate 1 "$JX/1a.txt"; LIMITE=600 bash $L/bl_gpu.sh "$JX/1b.txt" "$T/$EF" ecrans "fus=$FM" && grep -q "^ecrans :" "$JX/1b.txt" || rate 1 "$JX/1b.txt"; grep "^ecrans\|ignoree" "$JX/1b.txt" ;;
  2) for l in $LETTRES; do lettre_bonne $l && { echo "         planche $l deja cuite"; continue; }; jeu; rm -f "$F/2_$l"; garde 2_$l $(nom_planche $l); e2="$(empreinte 2)"; GPU=1 DUREE=2800 bash cockpit_d/outils/tour.sh bash refonte/porte6/cuissons.sh $l > "$JX/2_$l.txt" 2>&1 || rate 2 "planche $l, $JX/2_$l.txt et $M/journaux/cuit_$l.txt"; tail -1 "$JX/2_$l.txt"; echo "$e2" > "$F/2_$l"; done ;;
  3) garde 3 cockpit_d/socle/ensemble/{console,planche_centre}.{npy,json}; bash refonte/retours_copie6/console/suite.sh lumiere > "$JX/3.txt" 2>&1 || rate 3 "$JX/3.txt"; tail -3 "$JX/3.txt" ;;
  4) garde 4 cockpit_d/socle/ensemble/{coque,plafond,planche_cotes,sieges,volants}.{npy,json} cockpit_d/socle/ensemble/coque_raccord.npz; LIMITE=1500 bash $L/bl_gpu.sh "$JX/4.txt" "$T/$EN" zones=coque,plafond,planche_cotes,sieges,volants taille=2048 ech=256 && grep -q "ensemble terminee" "$JX/4.txt" || rate 4 "$JX/4.txt"; grep "ensemble\|ecrans" "$JX/4.txt" | tail -7 ;;
  5) garde 5 $M/ensemble_fus/*.npz $M/ensemble_fus/*.json; LIMITE=1500 bash $L/bl_gpu.sh "$JX/5.txt" "$T/$EF" cuit "fus=$FM" "dans=$LUM" lettres=CPG taille=2048 ech=512 && grep -q "fuselage terminee" "$JX/5.txt" || rate 5 "$JX/5.txt"; grep "^lumiere" "$JX/5.txt" ;;
  6) garde 6 $M/fus/projet/texture $M/fus/projet/texture.BLANC_NEUTRE $M/fus/projet/texture.NOIR_INTEGRAL; $AS 1.5 > "$JX/6.txt" 2>&1; grep -q "^ok     1.5" "$JX/6.txt" || rate 6 "$JX/6.txt" ;;
  7) garde 7 $M/ensemble_fus/raccord_?.npz cockpit_d/socle/ensemble/coque_raccord.npz; LIMITE=600 bash $L/bl_gpu.sh "$JX/7a.txt" "$T/$RL" geo "fus=$FM" "sortie=$LUM/geo.npz" && grep -q "^geometrie des joints ecrite" "$JX/7a.txt" || rate 7 "$JX/7a.txt"
     "$PYV" -X utf8 -B $RL calcul "fus=$FM" "dans=$LUM" "texture=$FM/projet/texture" "geo=$LUM/geo.npz" "poste=$T/cockpit_d/socle/ensemble" "contact=$T/$CC" > "$JX/7b.txt" 2>&1 && grep -q "^raccord termine" "$JX/7b.txt" || rate 7 "$JX/7b.txt"; grep "points de joint" "$JX/7b.txt"
     "$PYV" -X utf8 -B $EF applique "fus=$FM" "dans=$LUM" "texture=$FM/projet/texture" lettres=CPG > "$JX/7.txt" 2>&1 && posee || rate 7 "$JX/7.txt"; grep -q "raccord perime" "$JX/7.txt" && rate 7 "raccord perime, $JX/7.txt"; grep "^lumiere" "$JX/7.txt" ;;
  8) garde 8 $M/fus/projet/model $M/fus/projet/*.blend $M/fus/projet/*.json; for e in 1.6 1.7 1.8; do $AS $e > "$JX/8_$e.txt" 2>&1; grep -q "^ok     $e" "$JX/8_$e.txt" || { [ $e = 1.8 ] && echo "A VOIR 1.8 : $JX/8_1.8.txt" || rate 8 "$JX/8_$e.txt"; }; done; posee || rate 8 "une carte C, P ou G a ete reecrite apres l'etape 7" ;;
  esac; }
JX=$ESSAI_SEC; F=$ESSAI_SEC; GA=$ESSAI_SEC/avant; eval "$(declare -f fait | sed '1s/^fait/fait_vrai/')"; bash() { [ "$CASSE2" = "${@: -1}" ] && return 1; echo "cuisson factice ${@: -1}"; }
fait() { [ "$CASSE" = $1 ] && rate $1 "essai de panne"; if [ $1 = 2 ]; then fait_vrai 2; else echo "         (factice $1)"; fi; }
posee() { return 0; }; garde() { echo "         sauvegarde factice $1 : $(($# - 1)) fichiers"; }
if [ $MODE = pose ]; then
  for i in 1 2 3 4 5 6 7 8; do bon $i || { echo "etape $i pas faite ou perimee : lancer d'abord tout.sh sans mot"; exit 1; }; done; jeu
  bash refonte/porte6/suite3.sh > "$JX/pose.txt" 2>&1 || rate pose "$JX/pose.txt"; tail -4 "$JX/pose.txt"; jeu
  bash refonte/retours_copie6/console/suite.sh export > "$JX/export.txt" 2>&1 || rate export "$JX/export.txt"; grep -qi "perime" "$JX/export.txt" cockpit_d/integration/journaux/exporte.txt && rate export "une lumiere de zone ou un raccord est perime (zone recuite apres) : refait=3"; tail -4 "$JX/export.txt"
  bash refonte/porte6/ombres_tout.sh "$T/cockpit_d/integration/final/projet/" "$T/$L/ombres/pose_$(date +%m%d_%H%M)" > "$JX/ombres.txt" 2>&1; grep "vues faites\|^CRITERE\|^SILHOUETTES" "$JX/ombres.txt"; echo "POSE finie : rien n'est compile ni installe"; exit 0
fi
[ $MODE = tout ] && { jeu; memoire; [ -s $M/fus/fus1.blend ] || rate 0 "pas de fus1.blend : la reunion n'est pas faite"; }
nom_planche() { local n; case $1 in C) n=parois;; P) n=portes_int;; G) n=meubles;; S) n=sieges;; T) n=escalier_coffre;; D) n=ouvrants;; *) n=inconnu;; esac; ls $M/fus/${n}_*.png 2>/dev/null; }
# refait=N : les temoins tombent AVANT de commencer. Une panne en route, puis une relance sans ce mot, reprend donc bien a l'etape cassee
[ $MODE = tout ] && for i in 1 2 3 4 5 6 7 8; do [ $i -ge $REFAIT ] && { rm -f "$F/$i"; [ $i = 2 ] && rm -f "$F"/2_?; }; done; [ $MODE = tout ] && REFAIT=99
reste=0
for i in 1 2 3 4 5 6 7 8; do
  [ $i -gt $JUSQUA ] && break
  s=0; for d in $(avant $i); do case " $refaites " in *" $d "*) s=1;; esac; done
  if [ $s = 0 ] && bon $i; then echo "fait     $i  ${NOMS[$i]}"; continue; fi
  refaites="$refaites $i"; reste=$((reste + ${MIN[$i]}))
  if [ $MODE != tout ]; then echo "A FAIRE  $i  ${NOMS[$i]} (environ ${MIN[$i]} min)"; [ $MODE = sec ] && declare -f fait | sed -n "/^ *$i)/,/;;/p"; continue; fi
  jeu; memoire; echo "debut    $i  ${NOMS[$i]} $(date +%H:%M:%S)"; e="$(empreinte $i)"; rm -f "$F/$i"; fait $i; case $i in 6) e="$(empreinte 6)";; esac; echo "$e" > "$F/$i"; echo "ok       $i  $(date +%H:%M:%S)"
done
[ $MODE = tout ] && echo "LUMIERE PRETE. Rien n'est pose dans l'avion. Ensuite : bash $L/tout.sh pose" || echo "reste environ $reste min"

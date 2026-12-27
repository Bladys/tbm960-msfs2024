#!/bin/bash
# Assemblage final de la refonte : les etapes 1 a 6 de refonte/INTEGRATION.md, chacune relancable seule, avec sa preuve, son journal, et l'arret au premier echec.
#   bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/outils/assemblage.sh" liste              montre les etapes et celles qui sont faites
#   bash .../assemblage.sh 0                 prepare : controles d'entree, copie de surete, retouches gardees. A FAIRE UNE FOIS AVANT TOUTE POSE
#   bash .../assemblage.sh 1                 tout le chapitre 1 ; « 1.4 » une seule etape ; « 2 3 » deux chapitres ; « tout » de 0 a 6
#   ... reprend                              saute les etapes deja reussies (dossier faits/) et, dans 1.4 et 2.1, les planches deja cuites. Sans ce mot, une etape demandee est toujours refaite, cuissons comprises
#                                            refaire une etape rend perimees celles qui en dependent : « reprend » les refait. Il ne voit pas une source changee : dans ce cas, redemander l'etape par son numero
#                                            (les modules, eux, sont repris ou refaits d'apres leur source, avec ou sans « reprend »)
#   ... essai                                les etapes qui posent des fichiers disent ce qu'elles feraient, sans rien ecrire (1.9 2.2 2.7 2.9 3.3 3.7)
#   ... projet=<dossier> base=<dossier>      projet qui recoit (refonte/avion/projet) ; fabrications et journaux (refonte/assemblage)
#   ... lettres=ABFQDCGPTS places=3 lettres_moteur=MNIKWG       reglages des cuissons ; ATLAS=1024 devant la commande : essai rapide, dans un autre base=. Un dossier ne garde qu'une definition (atlas.txt), et un essai n'est jamais pose dans refonte/avion/projet
#   ... admis=NOM,NOM                        noms de noeuds, d'animations ou de composants retires, ou de composants changes, expres par une equipe : la preuve ne les compte pas comme perdus. Le redonner a 6.8
# Ne compile pas, n'installe pas, ne touche ni au jeu ni a TBM projet tempo/avion. Tout se fabrique dans <base> ; chaque fichier remplace dans le projet est d'abord mis de cote dans <base>/remplaces.
# projet et base doivent etre dans refonte ; un chemin relatif part du dossier ou la commande est lancee. Tout chemin qui mene a TBM projet tempo/avion est refuse, quelle que soit son ecriture.
# Longues etapes (en arriere-plan) : 1.1 1.2 1.4 1.7 2.1 2.3 2.8 3.1 3.6. Les Blender passent par la file commune du PC (ATTENTE, DEPART, PAUSE_JEU).
ICI_="$PWD"; . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; cd "/h/TBM 980/TBM 960/TBM projet tempo" || exit 1
TP="H:/TBM 980/TBM 960/TBM projet tempo"; RF="/h/TBM 980/TBM 960/TBM projet tempo/refonte"; PROJ="$A/projet"; BASE="$R/assemblage"; LT=ABFQDCGPTS; LM=MNIKWG; PLACES=3; ADMIS=; REPREND=0; ESSAI=0; VEUT=()
for a in "$@"; do case "$a" in projet=*) PROJ="$(cd "$ICI_" && cygpath -m -a -- "${a#*=}")";; base=*) BASE="$(cd "$ICI_" && cygpath -m -a -- "${a#*=}")";; lettres=*) LT="${a#*=}";; lettres_moteur=*) LM="${a#*=}";; places=*) PLACES="${a#*=}";; admis=*) ADMIS="${a#*=}";; reprend) REPREND=1;; essai) ESSAI=1;; *) VEUT+=("$a");; esac; done
# permis <chemin> : on suit les liens et les jonctions, puis on compare chaque dossier parent lui-meme (pas son nom) a la version stable et a refonte
permis() { local p q vu=1; p="$(realpath -m -- "$(cygpath -u "$1")")"; q="$p"; while :; do [ "$q" -ef "$TP/avion" ] && { echo "ECHEC  $1 mene a la version stable (TBM projet tempo/avion) : interdit"; return 1; }; [ "$q" -ef "$RF" ] && vu=0; [ "$q" = / ] || [ "$q" = . ] && break; q="$(dirname -- "$q")"; done; [ $vu = 0 ] || echo "ECHEC  $1 n'est pas dans refonte : interdit"; return $vu; }
permis "$PROJ" && permis "$BASE" || exit 2
[ -d "$PROJ/model" ] || { echo "ECHEC  pas de projet dans $PROJ"; exit 2; }
for d in "$PROJ"/*/ "$PROJ"/paquet/PackageSources/ "$PROJ"/paquet/PackageSources/SimObjects/Airplanes/*/; do [ ! -d "$d" ] || case "$(realpath -m -- "$(cygpath -u "$d")")" in "$(realpath -m -- "$(cygpath -u "$PROJ")")"/*) ;; *) echo "ECHEC  $d est un lien vers un autre dossier : y ecrire changerait l'original"; exit 2;; esac; done
VRAI=0; [ "$PROJ" -ef "$A/projet" ] && VRAI=1
G="$BASE/journaux"; FAITS="$BASE/faits"; COTE="$BASE/remplaces"; GARDE="$BASE/avant"; F="$BASE/fus"; TR_="$BASE/train"; HE="$BASE/helice"; AI="$BASE/aile"; CA="$BASE/cales"; MO="$BASE/moteur"; CO="$R/atelier/commun"; SIMO="$PROJ/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez"
export ATLAS=${ATLAS:-4096} PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1; ES=(); [ $ESSAI = 1 ] && ES=(essai=1); N=(cote="$COTE" "${ES[@]}")
[ ${#VEUT[@]} = 0 ] && VEUT=(liste)
mkdir -p "$G" "$FAITS"; [ $VRAI = 1 ] || export RETOUCHES="$BASE/comportements_poses"      # un projet d'essai a ses propres retouches gardees

py() { "$PY" -X utf8 -B "$@"; }
occupe() { local a=0; [ -e "$RF/PAUSE_JEU" ] && return 0; read -r a 2>/dev/null < "$RF/ATTENTE"; [ "$a" = 1 ]; }
# blf <script> <arguments> : un Blender par la file commune, 4 Go libres au moins ; rend le vrai code de Blender (la fonction bl de env.sh rend celui de grep) et refuse une erreur Python restee sans suite
blf() { local dit= s="$1" t="$G/blender_$BASHPID.txt" c; shift; while occupe || [ "$(awk '/^MemFree/ {print int($2 / 1048576)}' /proc/meminfo)" -lt "${MEMOIRE_MIN:-2}" ] || ! mkdir "$RF/DEPART" 2>/dev/null; do [ -z "$(find "$RF/DEPART" -maxdepth 0 -mmin +1 2>/dev/null)" ] || rmdir "$RF/DEPART" 2>/dev/null; [ -n "$dit" ] || { echo "(file d'attente du PC)"; dit=1; }; sleep $((5 + RANDOM % 5)); done
  timeout "${LIMITE:-7200}" "$B52" $O --python "$s" -- "$@" < /dev/null 2>&1 | grep -v -E "^(Blender 5|Read blend|Saved \"|Fra:|Info: |00:|$)|use_nodes|DeprecationWarning" | tee "$t"; c=${PIPESTATUS[0]}; [ $c = 0 ] && grep -q "^Traceback\|^AssertionError\|Error: Python" "$t" && c=9; [ $c = 0 ] || echo "ECHEC Blender, code $c"; return $c; }
planches() { mkdir -p "$1/texture" "$1/model"; cp -n "$PROJ"/texture/TBM960_{BANDES,TOLE,DETAIL_*,MOQUETTE,CARBONE}_*.png* "$1/texture/" 2>/dev/null; return 0; }      # images communes citees par plusieurs modeles : des copies, jamais des liens
pose() { py "$R/outils/pose_livraison.py" "$@"; }
preuve() { py "$R/outils/preuve_sans_perte.py" "$GARDE/model" "$PROJ/model" "$@" admis="$ADMIS"; }
preuve_pose() { ADMIS="$ADMIS,ISSUE_BAIE_MESH,TBM960_ZONE_DE_CLIC,FX_ECH_G,FX_ECH_D,CALES_POINT" preuve "$@"; }      # juste apres une pose : ces noeuds-la, c'est paquet.py qui les ajoute (6.4) ; la preuve finale (6.8) les exige
trappes() { py "$S/allonger_trappes.py" "$1" && py "$S/allonger_trappes.py" "$1" | tee "$G/trappes_2.log"; [ "$(grep -c "deja rallongee" "$G/trappes_2.log")" -ge 4 ] || { echo "ECHEC  trappes : le second passage ne les reconnait pas toutes"; return 1; }; }

# ---- 0 entree
e0_1() { local n=0
  cmp "$S/fiches_textures.py" "$CO/fiches_textures.py" && echo "ok     protection des fiches de texture : meme fichier des deux cotes" || n=1
  for f in "$S/exporter.py" "$S/exporter_moteur.py" "$S/exporter_train.py" "$CO/exporter.py"; do grep -q "fiches_textures.garde(PROJET)" "$f" && echo "ok     $f protege les fiches" || { echo "ECHEC  $f sans protection"; n=1; }; done; grep -q "remises apres l'exportateur" "$SF/exporter_fus.py" || { echo "ECHEC  exporter_fus.py sans protection"; n=1; }
  if grep -rnE "^[^#]*(import|from) .*\bvernis\b|vernis\.(pose|tout|py)" "$RP/avion/src" "$RP/atelier/commun" "$RP/chaine.sh" --include=*.py --include=*.sh | grep -v "/vernis.py:"; then echo "ECHEC  vernis.py est abandonne et pourtant appele"; n=1; else echo "ok     vernis.py n'est appele nulle part"; fi
  [ "$(df -k --output=avail /h | tail -1)" -gt 20000000 ] && echo "ok     plus de 20 Go libres" || { echo "ECHEC  moins de 20 Go libres"; n=1; }
  local z manque=; for z in porte_cabine porte_pilote escalier_coffre barre_capot tuyaux cables_moteur chaine_moteur train_avant train_principal helice_cales_tablette peaux_vitrages empennage_equipements ailes sieges cabine_parois cabine_meubles; do [ -s "$RF/$z/COMPTE_RENDU.md" ] || manque="$manque $z"; done
  [ -z "$manque" ] && echo "ok     toutes les zones ont rendu leur compte rendu" || echo "A VOIR zones sans compte rendu :$manque"; [ $n = 0 ] && echo "ENTREE conforme"; }
e0_2() { mkdir -p "$GARDE"; if [ -d "$GARDE/model" ]; then echo "copie de surete deja la, gardee telle quelle : $GARDE"; else cp -r --preserve=timestamps "$PROJ/model" "$GARDE/model.en_cours" && mv "$GARDE/model.en_cours" "$GARDE/model" || return 1; mkdir -p "$GARDE/paquet"; ( cd "$SIMO" && find . -type f ! -name "*.png" ! -name "*.bin" ! -name "*.gltf" ! -name "*.wem" -exec cp --parents -p {} "$(cygpath -u "$GARDE")/paquet/" \; ) || return 1; fi
  for f in "$PROJ"/*.blend "$PROJ"/*.json; do [ -e "$f" ] && [ ! -e "$GARDE/$(basename "$f")" ] && cp -p "$f" "$GARDE/"; done; py "$S/retouches.py" fige "$PROJ" && echo "SURETE faite"; }
# ---- 1 fuselage, empennage, portes, cabine
dessine_fus() { py "$SF/dessiner_fus.py" "$F"; }
e1_1() { mkdir -p "$F"; dessine_fus && py "$R/outils/construire_tout.py" "$SF" "$F" places=$PLACES seulement=1 && [ "$(ls "$F/modules/"mod_*.cle | wc -l)" -ge 11 ] && echo "MODULES construits"; }
e1_2() { LIMITE=9000 blf "$R/outils/faces_vues.py" "$F/modules" "$F/vues.npz" fils=6; }
e1_3() { blf "$SF/construire_fus.py" "$F" pieces="$F/modules" vues="$F/vues.npz"; }
# cuite <temoin> : planche cuite a cette definition, depuis ce fus1.blend et ces scripts ; ne sert qu'avec « reprend »
cuite() { local s; [ "$(cat "$1" 2>/dev/null)" = "$ATLAS" ] || return 1; for s in "$F/fus1.blend" "$SF"/{cuire_fus,cuisson,finitions,jeux_fus,mouvement_fus}.py; do [ "$1" -nt "$s" ] || return 1; done; }
e1_4() { local l t; for l in $(echo "$LT" | grep -o .); do t="$FAITS/cuit_$l"; [ $REPREND = 1 ] && cuite "$t" && { echo "planche $l deja cuite en $ATLAS"; continue; }; rm -f "$t"; LIMITE=9000 blf "$SF/cuire_fus.py" "$F" $l | tee "$G/1.4_$l.log"; grep -q "^cuisson finie" "$G/1.4_$l.log" || return 1; echo "$ATLAS" > "$t"; done; echo "CUISSONS finies"; }
etiquettes_fus() { dessine_fus && py "$SF/etiquettes_fus.py" "$F" "$F/projet/texture" && py - "$F" <<'PY'
import glob, json, os, sys
F = sys.argv[1]; P = json.load(open(os.path.join(F, "etiquettes.json")))["places"]; M = sorted(glob.glob(os.path.join(F, "modules", "mod_*.json"))); V = set()      # finaliser_fus.py cherche une place pour chaque etiquette construite : on le verifie ici, sans Blender
for f in M:
    j = json.load(open(f, encoding="utf-8")); V |= {d["nom"] for d in j["decors"]}
q = sorted(V - set(P)); print("ETIQUETTES : %d places, %d demandees par %d modules" % (len(P), len(V), len(M)))
if not M or not V or q: sys.exit("ECHEC  etiquettes sans dessin : " + (", ".join(q) or "aucun module ou aucune etiquette dans " + F))
PY
}
# relief des cuirs (rides, plis de tension, sillons des coutures) : entre la cuisson et la peinture ; une planche recuite repart de ses cartes neuves
cuirs() { local t l nom s; for t in "S sieges $SF/relief_sieges.py" "C parois $RP/cabine_parois/outils/relief_parois.py" "G meubles $RP/cabine_meubles/src/relief_meubles.py"; do l=${t%% *}; nom=${t#* }; s="${nom#* }"; nom=${nom%% *}; [ -s "$F/${nom}_normale.png" ] || { echo "ECHEC  relief : ${nom}_normale.png absent"; return 1; }
  [ "$FAITS/cuit_$l" -nt "$F/${nom}_normale_cuite.png" ] && rm -f "$F/${nom}"_*_cuite.png; SF_RELIEF="$SF" py "$s" "$F" | tail -3 | cut -c1-240; [ -s "$F/${nom}_normale_cuite.png" ] || { echo "ECHEC  relief de $nom non pose"; return 1; }; done; echo "RELIEF des cuirs pose"; }
e1_5() { cuirs || return 1; planches "$F/projet"; mkdir -p "$F/projet/texture.BLANC_NEUTRE" "$F/projet/texture.NOIR_INTEGRAL"; py "$SF/peindre_fus.py" "$F" "$F/projet/texture" "$LT" && etiquettes_fus; }
e1_6() { cp -n "$PROJ"/texture/*.png* "$F/projet/texture/"; blf "$SF/finaliser_fus.py" "$F" "$F/projet"; }      # cp -n : les planches figees et celles des autres modeles, sans toucher a celles qui viennent d'etre peintes
e1_7() { mkdir -p "$F/cache"; blf "$SF/exporter_fus.py" "$F/projet" "$F/cache" && py "$SF/verifier_export_fus.py" "$F/projet/model"; }
e1_8() { blf "$SF/controle_fus.py" "$F/fus1.blend"; }      # fus1 : avant finition (apres, les matieres ont change de nom et tout parait inconnu)
e1_9() { local l p=TBM960_ETIQUETTES_; for l in $(py -c "import sys; sys.path.insert(0, sys.argv[1]); import jeux_fus as J; print(' '.join(J.JEUX[l]['mat'] for l in sys.argv[2] if l in J.JEUX))" "$SF" "$LT" | tr -d '\r'); do case $l in TBM960_*) p="$p,${l}_";; *) p="$p,TBM960_${l}_";; esac; done; echo "planches posees : $p"
  pose "$F/projet" "$PROJ" modeles=TBM960_FUSELAGE,TBM960_EMPENNAGE,TBM960_PORTES,TBM960_CABINE comportements=neufs textures="$p" fichiers=TBM960_FUSELAGE.blend,TBM960_FUSELAGE_EXPORT.blend,feux.json,fuselage.json "${N[@]}" && preuve_pose TBM960_FUSELAGE TBM960_EMPENNAGE TBM960_PORTES TBM960_CABINE; }
# ---- 2 moteur, capot, train avant, helice
e2_1() { local d=; [ $REPREND = 1 ] || d=depuis=etiquettes; bash "$RF/outils/moteur_final.sh" "$MO" $LM $d; }      # sans « reprend », tout est refait ; moteur_final.sh, seul, saute ce qui est fini
e2_2() { bash "$RF/outils/moteur_pose.sh" "$MO" projet="$PROJ" travail=non "${ES[@]}" && { [ $ESSAI = 1 ] || py "$S/retouches.py" pose "$PROJ" TBM960_MOTEUR TBM960_CAPOT; } && preuve_pose TBM960_MOTEUR TBM960_CAPOT; }
e2_3() { mkdir -p "$TR_"; py "$S/dessiner_train.py" "$TR_" && ls "$TR_/decors/"*.png > /dev/null && blf "$S/construire_train.py" "$TR_" && blf "$S/cuire_train.py" "$TR_" TSR; }
e2_4() { planches "$TR_/projet"; mkdir -p "$TR_/projet/texture.BLANC_NEUTRE" "$TR_/projet/texture.NOIR_INTEGRAL"; py "$S/peindre_train.py" "$TR_" "$TR_/projet/texture" TSR; }
e2_5() { blf "$S/finaliser_train.py" "$TR_" "$TR_/projet"; }
# exporter_train.py ne retire les pieces provisoires du ventre que s'il voit TBM960_FUSELAGE.blend a cote de lui : le vrai fuselage les remplace
e2_6() { cp -p "$PROJ/TBM960_FUSELAGE.blend" "$TR_/projet/" && blf "$S/exporter_train.py" "$TR_/projet" "$TR_/cache" && sans_ventre "$TR_/projet/model" && trappes "$TR_/projet/model" && py "$S/verifier_export_train.py" "$TR_/projet/model"; }
sans_ventre() { if grep -l "VENTRE_ARRIERE" "$1"/TBM960_TRAIN_LOD*.gltf; then echo "ECHEC  le ventre provisoire est encore dans ces modeles : il doublerait la peau du fuselage"; return 1; else echo "ok     pas de ventre provisoire dans le train"; fi; }
e2_7() { sans_ventre "$TR_/projet/model" && pose "$TR_/projet" "$PROJ" modeles=TBM960_TRAIN comportements=neufs textures=TBM960_TRAIN_ALBD,TBM960_TRAIN_COMP,TBM960_TRAIN_NORM,TBM960_SOUTE_,TBM960_ROUE_ fichiers=TBM960_TRAIN.blend,TBM960_TRAIN_EXPORT.blend "${N[@]}" && { [ $ESSAI = 1 ] || py "$S/ressorts.py" "$PROJ"; } && preuve_pose TBM960_TRAIN; }      # comportements de la source, puis les reglages des ressorts
e2_8() { planches "$HE/projet"; bash "$RF/helice_cales_tablette/outils/chaine_helice.sh" "$HE" $ATLAS wvacupfe; }
e2_9() { pose "$HE/projet" "$PROJ" modeles=TBM960_HELICE comportements=neufs textures=TBM960_HELICE_,TBM960_CONE_ fichiers=TBM960_HELICE.blend,TBM960_HELICE_EXPORT.blend "${N[@]}" && cone_noir && { [ $ESSAI = 1 ] || py "$S/retouches.py" pose "$PROJ" TBM960_HELICE; } && preuve TBM960_HELICE; }
# le noir integral porte le CONE et l'HELICE de CONE_NOIR, que la chaine de l'helice ne peint pas : ils y sont recopies (l'ancien mis de cote, sinon 5.1 et 5.2 s'arretent)
cone_noir() { local q=(cote="$COTE"); [ $ESSAI = 1 ] && q+=(sec); TBM_PROJET="$PROJ" RS_TRAVAIL="$BASE/livree/travail" py "$RF/livree/outils/cone_noir.py" "${q[@]}"; }
# ---- 3 ailes, trains principaux, cales
etiquettes_at() { local c; py "$CO/dessiner.py" || return 1; py "$CO/etiquettes.py" "$1" "$1/projet/texture" > "$1/etiquettes.log" 2>&1; c=$?; cat "$1/etiquettes.log"; ! grep -q "images absentes" "$1/etiquettes.log" || { echo "ECHEC  etiquettes sans dessin"; c=1; }; return $c; }
famille() { local f=$1 d=$2; shift 2; ( export FAMILLE=$f; mkdir -p "$d/cache" "$d/projet/texture.BLANC_NEUTRE" "$d/projet/texture.NOIR_INTEGRAL"; planches "$d/projet"; "$@" ); }
e3_1() { fabrique() { py "$CO/construire_tout.py" "$AI" places=$PLACES && blf "$CO/cuire.py" "$AI"; }; famille aile "$AI" fabrique; }
e3_2() { finit() { py "$CO/peindre.py" "$AI" "$AI/projet/texture" && etiquettes_at "$AI" && blf "$CO/finaliser.py" "$AI" "$AI/projet" && blf "$CO/exporter.py" "$AI/projet" "$AI/cache" && py "$CO/verifier_famille.py" "$AI/projet/model"; }; famille aile "$AI" finit; }
e3_3() { pose "$AI/projet" "$PROJ" modeles=TBM960_AILE_GAUCHE,TBM960_AILE_DROITE,TBM960_TRAIN_GAUCHE,TBM960_TRAIN_DROIT comportements=neufs textures=TBM960_AILE_,TBM960_VOILURE_,TBM960_MECANISME_AILE_,TBM960_TRAIN_PRINCIPAL_,TBM960_PUITS_PRINCIPAL_ fichiers=TBM960_AILES.blend,TBM960_AILES_EXPORT.blend "${N[@]}"; }
e3_4() { py "$S/lisse_metal.py" "$PROJ" && py "$S/lisse_metal.py" "$PROJ" verifie && py "$S/ressorts.py" "$PROJ" && preuve TBM960_AILE_GAUCHE TBM960_AILE_DROITE TBM960_TRAIN_GAUCHE TBM960_TRAIN_DROIT; }
e3_5() { local n=0 m; for m in Aile_Gauche Aile_Droite Train_Gauche Train_Droit; do grep -q "TBM960_$m/" "$SIMO/presets/Rays/TBM960_Nez/config/attached_objects.cfg" && echo "ok     $m declare" || { echo "ECHEC  $m absent de attached_objects.cfg"; n=1; }; done; [ $n = 0 ] && echo "AILES declarees (integration_ailes.py et ailes_paquet.py : faits une fois pour toutes, ne pas les relancer)"; }
e3_6() { cales() { py "$CO/construire_tout.py" "$CA" places=1 && blf "$CO/cuire.py" "$CA" && py "$CO/peindre.py" "$CA" "$CA/projet/texture" && etiquettes_at "$CA" && blf "$CO/finaliser.py" "$CA" "$CA/projet" && blf "$CO/exporter.py" "$CA/projet" "$CA/cache" && py "$CO/verifier_famille.py" "$CA/projet/model"; }; famille cales "$CA" cales; }
e3_7() { pose "$CA/projet" "$PROJ" modeles=TBM960_CALES_AVANT,TBM960_CALES_GAUCHE,TBM960_CALES_DROITE comportements=neufs textures=TBM960_CALES_ fichiers=TBM960_CALES.blend,TBM960_CALES_EXPORT.blend "${N[@]}" && preuve TBM960_CALES_AVANT TBM960_CALES_GAUCHE TBM960_CALES_DROITE; }
# ---- 4 groupe de parc : le Guinault n'est pas encore livre ; l'etape refuse de deviner
e4_1() { local x="$TP/atelier/gb23/assemble.sh"; [ -f "$x" ] || { echo "ECHEC  le Guinault n'a pas encore sa commande d'assemblage. Ecrire atelier/gb23/assemble.sh <projet> (modele, textures, comportements, son, textes ; ancien module range dans refonte/ancien_groupe_parc), puis relancer cette etape"; return 1; }; bash "$x" "$PROJ" && preuve TBM960_GROUPE_PARC && echo "GROUPE DE PARC pose"; }
# ---- 5 textures et livrees
e5_1() { py - "$PROJ" "$COTE" <<'PY'
import filecmp, os, sys
P, C = sys.argv[1:]; mal = n = 0; T = os.path.join(C, "texture")      # chaque planche neutre remplacee pendant l'assemblage doit l'avoir ete aussi dans les livrees qui la repeignent
for f in sorted(os.listdir(T)) if os.path.isdir(T) else []:
    if not f.endswith(".png") or filecmp.cmp(os.path.join(T, f), os.path.join(P, "texture", f), shallow=False): continue
    n += 1
    for d in ("texture.BLANC_NEUTRE", "texture.CONE_NOIR", "texture.NOIR_INTEGRAL"):
        if os.path.exists(os.path.join(P, d, f)) and not os.path.exists(os.path.join(C, d, f)): print("ECHEC ", d, f, ": la planche neutre a change, pas celle-ci"); mal += 1
print("LIVREES de base :", "a jour, %d planche(s) neutre(s) remplacee(s)" % n if not mal else "%d image(s) a repeindre" % mal); sys.exit(bool(mal))
PY
}
e5_2() { py "$S/paquet.py" "$PROJ" > "$G/5.2_paquet.log" 2>&1 || { grep "ECHEC\|Error" "$G/5.2_paquet.log" | head -5; return 1; }      # la livree part de Noir_Integral tel qu'il est DANS LE PAQUET : il faut d'abord y copier les planches neuves
  local d L="$PROJ/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/liveries/Rays/Raystudio_N530VX"      # l'ancienne livree est mise de cote une fois ; pose.py ecrit a cote puis remplace (jamais a travers un lien physique, ce que faisait livree_060.py)
  [ -d "$COTE/livree_ancienne" ] || { mkdir -p "$COTE/livree_ancienne.en_cours" && cp -rp "$PROJ/texture.RAYSTUDIO_N530VX" "$L" "$COTE/livree_ancienne.en_cours/" && mv "$COTE/livree_ancienne.en_cours" "$COTE/livree_ancienne" || return 1; }
  ( cd "$RF/livree/outils" && export RS_SORTIE="$BASE/livree/Raystudio_N530VX" TBM_PROJET="$PROJ" RS_TRAVAIL="$BASE/livree/travail" && py livree.py && py pose.py && py pose.py sec | tee "$G/5.2_second.log" ) && grep -q "^0 fichiers a poser" "$G/5.2_second.log" && echo "LIVREE posee"; }
e5_3() { local c; py "$R/outils/poids_textures.py" "$PROJ" livree=RAYSTUDIO_N530VX limite=1100 > "$G/5.3_poids.txt" 2>&1; c=$?; cat "$G/5.3_poids.txt"; awk '/ images, .* Mo/ && $5 + 0 > 1065 && $5 + 0 <= 1100 {print "A VOIR " $5 " Mo : sous le plafond de 1100, au-dessus de la visee de 1065"}' "$G/5.3_poids.txt"; return $c; }
# ---- 6 apres l'export
e6_1() { py "$S/retouches.py" pose "$PROJ" && py "$S/retouches.py" verifie "$PROJ" && trappes "$PROJ/model" && py "$S/lisse_metal.py" "$PROJ" && py "$S/lisse_metal.py" "$PROJ" verifie && echo "RETOUCHES en place"; }
e6_2() { py "$TP/cockpit_d/g3000/outils/lueur_tablette.py" "$PROJ/model/TBM960_TABLETTE.xml" && [ "$(grep -c '"TABLETTE_ECRAN_LUEUR"' "$PROJ/model/TBM960_TABLETTE.xml")" = 1 ] && echo "TABLETTE : regle de lumiere en place"; }
e6_3() { py "$RF/decoupe/coupe_paquet.py" "$PROJ" && py "$S/extraits_integration.py" "$PROJ"; }
e6_4() { py "$S/paquet.py" "$PROJ"; }
e6_5() { py "$S/paquet.py" "$PROJ" | tee "$G/6.5_second.log"; grep -q "^0 fichiers copies ou mis a jour" "$G/6.5_second.log" && grep -q "RESULTAT : tout est conforme" "$G/6.5_second.log" && echo "SECOND PASSAGE sans effet"; }
e6_6() { py "$S/verifier_integration.py" "$PROJ"; }
e6_7() { local n=0; py "$S/verifier_accord_textures.py" "$PROJ" || n=1; py "$RF/decoupe/verifie_noms.py" "$PROJ" || n=1; local v="$TP/paquet/brouillon/cameras_verification/verifier_cfg.py"      # ce controle date de la 0.3.0 et refuse sept cameras ajoutees depuis : on ne compte que ce que la version stable (lue seulement) n'a pas
  py "$v" "$SIMO/common" | grep "\.cfg : \|Error" | grep -v " sections, " | sort -u > "$G/6.7_ici.txt"; py "$v" "$TP/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common" | grep "\.cfg : \|Error" | grep -v " sections, " | sort -u > "$G/6.7_stable.txt"
  if comm -23 "$G/6.7_ici.txt" "$G/6.7_stable.txt" | grep .; then echo "ECHEC  reglages : defauts nouveaux ci-dessus"; n=1; else echo "ok     cameras et reglages : rien de plus que dans la version stable ($(wc -l < "$G/6.7_ici.txt") remarques connues)"; fi
  [ $n = 0 ] && echo "CONTROLES finis"; }      # verifier_export_fus.py ne vaut que juste apres l'export (1.7) : plein_format.py change ensuite l'ecriture des cables, et sa mesure devient fausse
e6_8() { preuve TBM960_{FUSELAGE,EMPENNAGE,PORTES,CABINE,CAPOT,MOTEUR,HELICE,TRAIN,TRAIN_GAUCHE,TRAIN_DROIT,AILE_GAUCHE,AILE_DROITE,CALES_AVANT,CALES_GAUCHE,CALES_DROITE,CALES_ZONES,POSTE,TABLETTE}; }

ETAPES=("0.1|entree : fichiers communs, protections, place|ENTREE conforme" "0.2|copie de surete et retouches gardees|SURETE faite"
"1.1|fuselage : modules|MODULES construits" "1.2|fuselage : faces jamais vues (30 a 35 min)|^total : " "1.3|fuselage : reunion|^enregistre " "1.4|fuselage : cuissons|CUISSONS finies" "1.5|fuselage : peinture et etiquettes|peinture terminee" "1.6|fuselage : finition|ecart de pose le plus grand" "1.7|fuselage : export des quatre modeles et controle|RESULTAT : tout est conforme" "1.8|fuselage : controle des pieces|RESULTAT : conforme" "1.9|fuselage : pose, preuve|PREUVE : 0 echec"
"2.1|moteur et capot : fabrication|=== fini.*code 0" "2.2|moteur et capot : pose, retouches, preuve|PREUVE : 0 echec" "2.3|train avant : modules et cuisson|^cuisson finie" "2.4|train avant : peinture|peinture terminee" "2.5|train avant : finition|ecart de pose le plus grand" "2.6|train avant : export, trappes, controle|RESULTAT : tout est conforme" "2.7|train avant : pose et preuve|PREUVE : 0 echec" "2.8|helice : fabrication|^exporter " "2.9|helice : pose, retouches, preuve|PREUVE : 0 echec"
"3.1|ailes et trains principaux : modules et cuisson|^cuisson finie" "3.2|ailes : peinture, finition, export, controle|RESULTAT : tout est conforme" "3.3|ailes : pose|^LIVRAISON" "3.4|ailes : metal, ressorts, preuve|PREUVE : 0 echec" "3.5|ailes : declarees dans le paquet|^AILES declarees" "3.6|cales : fabrication|RESULTAT : tout est conforme" "3.7|cales : pose et preuve|PREUVE : 0 echec"
"4.1|groupe de parc Guinault|GROUPE DE PARC pose" "5.1|livrees de base a jour|LIVREES de base : a jour" "5.2|livree Raystudio N530VX|LIVREE posee" "5.3|poids des images|"
"6.1|apres export : retouches, trappes, metal|RETOUCHES en place" "6.2|apres export : lumiere de la tablette|TABLETTE : regle" "6.3|reglages coupes en quatre, extraits d'integration|extraits d'integration" "6.4|paquet, premier passage|RESULTAT : tout est conforme" "6.5|paquet, second passage sans effet|SECOND PASSAGE sans effet" "6.6|controle de l'integration|RESULTAT : tout est conforme" "6.7|textures, noms, cameras|CONTROLES finis" "6.8|preuve : rien de perdu depuis la copie de surete|PREUVE : 0 echec")

# un temoin par etape reussie : faits/<numero> contient « ok <date> » ; « refaite » pendant qu'elle tourne ou si elle a echoue
fait() { grep -qs "^ok" "$FAITS/$1"; }
# perime <numero> : refaire une etape rend perimees les suivantes de sa chaine ; une pose, les chapitres 5 et 6
CH5="5.1 5.2 5.3"; CH6="6.1 6.2 6.3 6.4 6.5 6.6 6.7 6.8"
perime() { local s x; case $1 in 1.*) s="1.1 1.2 1.3 1.4 1.5 1.6 1.7 1.8 1.9";; 2.[12]) s="2.1 2.2";; 2.[3-7]) s="2.3 2.4 2.5 2.6 2.7";; 2.*) s="2.8 2.9";; 3.[1-4]) s="3.1 3.2 3.3 3.4";; 3.[67]) s="3.6 3.7";; 5.*) s="$CH5 $CH6";; 6.*) s="$CH6";; *) s="$1";; esac
  s=" $s "; s="${s#* $1 }"; case $1 in 1.9|2.2|2.7|2.9|3.3|3.4|3.7|4.1) s="$s $CH5 $CH6";; esac
  for x in $s; do ! fait "$x" || echo "perimee : $1 a ete refaite" > "$FAITS/$x"; done; return 0; }
# definition <numero> : un dossier de fabrication ne melange jamais deux definitions, et un essai rapide n'est jamais pose dans la copie de travail
definition() { local d; case $1 in 1.*|2.*|3.[123467]) d="$(cat "$BASE/atlas.txt" 2>/dev/null)"; [ -z "$d" ] || [ "$d" = "$ATLAS" ] || { echo "ECHEC  $1 : $BASE a ete cuit en $d, pas en $ATLAS. Donner un autre base=, ou ATLAS=$d devant la commande"; return 1; };; esac
  case $1 in 1.9|2.2|2.7|2.9|3.3|3.7) [ "$ATLAS" = 4096 ] || [ $VRAI = 0 ] || [ $ESSAI = 1 ] || { echo "ECHEC  $1 : essai en $ATLAS, jamais pose dans la copie de travail"; return 1; };; 1.4|2.1|2.3|2.8|3.1|3.6) echo "$ATLAS" > "$BASE/atlas.txt";; esac; return 0; }
lance() { local n=$1 titre=$2 attendu=$3 j="$G/$1.log" t=$SECONDS c
  definition "$n" || return 1
  [ $REPREND = 1 ] && fait "$n" && { echo "garde  $n  $titre"; return 0; }
  [ "$n" = 0.1 ] || [ "$n" = 0.2 ] || [ -d "$GARDE/model" ] || { echo "ECHEC  $n : faire d'abord « assemblage.sh 0 » (copie de surete)"; return 1; }
  [ $ESSAI = 1 ] || { echo refaite > "$FAITS/$n"; perime "$n"; }; echo "...    $n  $titre  $(date +%H:%M:%S)"; "e${n/./_}" > "$j" 2>&1; c=$?
  if [ $c = 0 ] && { [ -z "$attendu" ] || grep -qE "$attendu" "$j"; }; then [ $ESSAI = 1 ] || echo "ok $(date '+%d/%m %H:%M:%S')" > "$FAITS/$n"; echo "ok     $n  $titre  ($((SECONDS - t)) s)  $(grep -hE "${attendu:-.}" "$j" | tail -1 | cut -c1-160)"; [ "$(grep -c "^A VOIR" "$j")" = 0 ] || { echo "       $(grep -c "^A VOIR" "$j") ligne(s) A VOIR :"; grep -h "^A VOIR" "$j" | head -4 | cut -c1-220; }
  else echo "ECHEC  $n  $titre  (code $c, $((SECONDS - t)) s) : $j"; grep -hE "ECHEC|Error|Traceback|A REGARDER" "$j" | head -6 | cut -c1-260; [ -s "$j" ] || echo "       journal vide"; return 1; fi; }

if [ "${VEUT[0]}" = liste ]; then for x in "${ETAPES[@]}"; do IFS='|' read -r n t a <<< "$x"; echo "$(fait "$n" && echo "faite " || echo "  -   ") $n  $t"; done; exit 0; fi
[ "${VEUT[0]}" = tout ] && VEUT=(0 1 2 3 4 5 6)
{ echo "=== $(date '+%d/%m %H:%M:%S')  ${VEUT[*]}  projet=$PROJ  ATLAS=$ATLAS"
  for v in "${VEUT[@]}"; do vu=0; for x in "${ETAPES[@]}"; do IFS='|' read -r n t a <<< "$x"; case "$n" in "$v"|"$v".*) vu=1; lance "$n" "$t" "$a" || { echo "arret. Corriger, puis relancer la meme etape, ou la meme commande avec « reprend »."; exit 1; };; esac; done; [ $vu = 1 ] || { echo "ECHEC  etape inconnue : $v"; exit 2; }; done
  echo "=== fini $(date +%H:%M:%S)"; } 2>&1 | tee -a "$BASE/assemblage.log"; exit ${PIPESTATUS[0]}

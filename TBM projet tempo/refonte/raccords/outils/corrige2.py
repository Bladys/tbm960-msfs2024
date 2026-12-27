"""Seconde passe sur assemblage.sh et pose_livraison.py, apres le controle independant du 25/12 (faite une fois)."""
import os
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + "/"
def change(f, L):
    t = open(f, encoding="utf-8").read()
    for a, b in L: assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, b)
    open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f); print(os.path.basename(f), len(L), "changements")
change(R + "outils/assemblage.sh", [
("#   ... reprend                              saute les etapes deja reussies (dossier faits/) ; sans ce mot, une etape demandee est toujours refaite\n",
 "#   ... reprend                              saute les etapes deja reussies (dossier faits/) et, dans 1.4 et 2.1, les planches deja cuites. Sans ce mot, une etape demandee est toujours refaite, cuissons comprises\n"
 "#                                            refaire une etape rend perimees celles qui en dependent : « reprend » les refait. Il ne voit pas une source changee : dans ce cas, redemander l'etape par son numero\n"
 "#                                            (les modules, eux, sont repris ou refaits d'apres leur source, avec ou sans « reprend »)\n"),
("ATLAS=1024 devant la commande : essai rapide, jamais pour livrer\n",
 "ATLAS=1024 devant la commande : essai rapide, dans un autre base=. Un dossier ne garde qu'une definition (atlas.txt), et un essai n'est jamais pose dans refonte/avion/projet\n"),
('# Longues etapes', '# projet et base doivent etre dans refonte ; un chemin relatif part du dossier ou la commande est lancee. Tout chemin qui mene a TBM projet tempo/avion est refuse, quelle que soit son ecriture.\n# Longues etapes'),
('. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; cd "/h/', 'ICI_="$PWD"; . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; cd "/h/'),
('projet=*) PROJ="$(cygpath -m "${a#*=}")";; base=*) BASE="$(cygpath -m "${a#*=}")";;', 'projet=*) PROJ="$(cd "$ICI_" && cygpath -m -a -- "${a#*=}")";; base=*) BASE="$(cd "$ICI_" && cygpath -m -a -- "${a#*=}")";;'),
('case "$PROJ" in *"TBM projet tempo/avion"*|"$W/avion"*) echo "ECHEC  $PROJ est la version stable : interdit"; exit 2;; esac\n[ -d "$PROJ/model" ] || { echo "ECHEC  pas de projet dans $PROJ"; exit 2; }\n',
'''# permis <chemin> : on suit les liens et les jonctions, puis on compare chaque dossier parent lui-meme (pas son nom) a la version stable et a refonte
permis() { local p q vu=1; p="$(realpath -m -- "$(cygpath -u "$1")")"; q="$p"; while :; do [ "$q" -ef "$TP/avion" ] && { echo "ECHEC  $1 mene a la version stable (TBM projet tempo/avion) : interdit"; return 1; }; [ "$q" -ef "$RF" ] && vu=0; [ "$q" = / ] || [ "$q" = . ] && break; q="$(dirname -- "$q")"; done; [ $vu = 0 ] || echo "ECHEC  $1 n'est pas dans refonte : interdit"; return $vu; }
permis "$PROJ" && permis "$BASE" || exit 2
[ -d "$PROJ/model" ] || { echo "ECHEC  pas de projet dans $PROJ"; exit 2; }
for d in "$PROJ"/*/ "$PROJ"/paquet/PackageSources/ "$PROJ"/paquet/PackageSources/SimObjects/Airplanes/*/; do [ ! -d "$d" ] || case "$(realpath -m -- "$(cygpath -u "$d")")" in "$(realpath -m -- "$(cygpath -u "$PROJ")")"/*) ;; *) echo "ECHEC  $d est un lien vers un autre dossier : y ecrire changerait l'original"; exit 2;; esac; done
VRAI=0; [ "$PROJ" -ef "$A/projet" ] && VRAI=1
'''),
('[ "$PROJ" = "$A/projet" ] || export', '[ $VRAI = 1 ] || export'),
('e1_1() { mkdir -p "$F"; py ', '''dessine_fus() { py "$SF/dessiner_fus.py" "$F"; }
e1_1() { mkdir -p "$F"; dessine_fus && py '''),
('''e1_4() { local l; for l in $(echo "$LT" | grep -o .); do [ -e "$FAITS/cuit_$l" ] && [ "$FAITS/cuit_$l" -nt "$F/fus1.blend" ] && { echo "planche $l deja cuite"; continue; }; LIMITE=9000 blf "$SF/cuire_fus.py" "$F" $l | tee "$G/1.4_$l.log"; grep -q "^cuisson finie" "$G/1.4_$l.log" || return 1; touch "$FAITS/cuit_$l"; done; echo "CUISSONS finies"; }''',
'''# cuite <temoin> : planche cuite a cette definition, depuis ce fus1.blend et ces scripts ; ne sert qu'avec « reprend »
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
}'''),
('"$LT" && py "$SF/etiquettes_fus.py" "$F" "$F/projet/texture"; }', '"$LT" && etiquettes_fus; }'),
('e2_1() { bash "$RF/outils/moteur_final.sh" "$MO" $LM; }', 'e2_1() { local d=; [ $REPREND = 1 ] || d=depuis=etiquettes; bash "$RF/outils/moteur_final.sh" "$MO" $LM $d; }      # sans « reprend », tout est refait ; moteur_final.sh, seul, saute ce qui est fini'),
('e2_3() { blf "$S/construire_train.py"', 'e2_3() { mkdir -p "$TR_"; py "$S/dessiner_train.py" "$TR_" && ls "$TR_/decors/"*.png > /dev/null && blf "$S/construire_train.py"'),
('e2_6() { blf "$S/exporter_train.py" "$TR_/projet" "$TR_/cache" && trappes "$TR_/projet/model" && py "$S/verifier_export_train.py" "$TR_/projet/model"; }',
'''# exporter_train.py ne retire les pieces provisoires du ventre que s'il voit TBM960_FUSELAGE.blend a cote de lui : le vrai fuselage les remplace
e2_6() { cp -p "$PROJ/TBM960_FUSELAGE.blend" "$TR_/projet/" && blf "$S/exporter_train.py" "$TR_/projet" "$TR_/cache" && sans_ventre "$TR_/projet/model" && trappes "$TR_/projet/model" && py "$S/verifier_export_train.py" "$TR_/projet/model"; }
sans_ventre() { if grep -l "VENTRE_ARRIERE" "$1"/TBM960_TRAIN_LOD*.gltf; then echo "ECHEC  le ventre provisoire est encore dans ces modeles : il doublerait la peau du fuselage"; return 1; else echo "ok     pas de ventre provisoire dans le train"; fi; }'''),
('e2_7() { pose "$TR_/projet" "$PROJ" modeles=TBM960_TRAIN textures', 'e2_7() { sans_ventre "$TR_/projet/model" && pose "$TR_/projet" "$PROJ" modeles=TBM960_TRAIN comportements=neufs textures'),
('TBM960_TRAIN_EXPORT.blend "${N[@]}" && preuve_pose TBM960_TRAIN; }', 'TBM960_TRAIN_EXPORT.blend "${N[@]}" && { [ $ESSAI = 1 ] || py "$S/ressorts.py" "$PROJ"; } && preuve_pose TBM960_TRAIN; }      # comportements de la source, puis les reglages des ressorts'),
('modeles=TBM960_HELICE textures', 'modeles=TBM960_HELICE comportements=neufs textures'),
('famille() { local f=$1', '''etiquettes_at() { py "$CO/dessiner.py" && py "$CO/etiquettes.py" "$1" "$1/projet/texture" | tee "$1/etiquettes.log" && { ! grep -q "images absentes" "$1/etiquettes.log" || { echo "ECHEC  etiquettes sans dessin"; return 1; }; }; }
famille() { local f=$1'''),
('"$AI/projet/texture" && py "$CO/etiquettes.py" "$AI" "$AI/projet/texture"', '"$AI/projet/texture" && etiquettes_at "$AI"'),
('"$CA/projet/texture" && py "$CO/etiquettes.py" "$CA" "$CA/projet/texture"', '"$CA/projet/texture" && etiquettes_at "$CA"'),
('limite=1070; }', 'limite=1100 | tee "$G/5.3_poids.txt" && awk \'/ images, / {gsub(",", ".", $5); if ($5 + 0 > 1065) print "A VOIR " $5 " Mo : sous le plafond de 1100, au-dessus de la visee de 1065"}\' "$G/5.3_poids.txt"; }'),
('fait() { grep -qs "^ok" "$FAITS/$1"; }\n', '''fait() { grep -qs "^ok" "$FAITS/$1"; }
# perime <numero> : refaire une etape rend perimees les suivantes de sa chaine ; une pose, les chapitres 5 et 6
CHAINES=("1.1 1.2 1.3 1.4 1.5 1.6 1.7 1.8 1.9 5" "2.1 2.2 5" "2.3 2.4 2.5 2.6 2.7 5" "2.8 2.9 5" "3.1 3.2 3.3 3.4 5" "3.6 3.7 5" "4.1 5" "5.1 5.2 5.3 6" "6.1 6.2 6.3 6.4 6.5 6.6 6.7 6.8")
perime() { local c x y vu; for c in "${CHAINES[@]}"; do vu=0; for x in $c; do if [ $vu = 1 ]; then case $x in 5) y="5.1 5.2 5.3 6.1 6.2 6.3 6.4 6.5 6.6 6.7 6.8";; 6) y="6.1 6.2 6.3 6.4 6.5 6.6 6.7 6.8";; *) y=$x;; esac; case "$x:$1" in 5:*.9|5:2.2|5:2.7|5:3.3|5:3.4|5:3.7|5:4.1|6:*|*.*:*) for x in $y; do fait "$x" && echo "perimee : $1 a ete refaite" > "$FAITS/$x"; done;; esac; fi; [ "$x" = "$1" ] && vu=1; done; done; return 0; }
# definition <numero> : un dossier de fabrication ne melange jamais deux definitions, et un essai rapide n'est jamais pose dans la copie de travail
definition() { local d; case $1 in 1.*|2.*|3.[123467]) d="$(cat "$BASE/atlas.txt" 2>/dev/null)"; [ -z "$d" ] || [ "$d" = "$ATLAS" ] || { echo "ECHEC  $1 : $BASE a ete cuit en $d, pas en $ATLAS. Donner un autre base=, ou ATLAS=$d devant la commande"; return 1; };; esac
  case $1 in 1.9|2.2|2.7|2.9|3.3|3.7) [ "$ATLAS" = 4096 ] || [ $VRAI = 0 ] || [ $ESSAI = 1 ] || { echo "ECHEC  $1 : essai en $ATLAS, jamais pose dans la copie de travail"; return 1; };; 1.4|2.1|2.3|2.8|3.1|3.6) echo "$ATLAS" > "$BASE/atlas.txt";; esac; return 0; }
'''),
('  [ $ESSAI = 1 ] || echo refaite > "$FAITS/$n"; echo "...', '  definition "$n" || return 1; [ $ESSAI = 1 ] || { echo refaite > "$FAITS/$n"; perime "$n"; }; echo "...'),
])
change(R + "outils/pose_livraison.py", [
('assert F != P and os.path.isdir(os.path.join(P, "model")), P\n', '''assert F != P and os.path.isdir(os.path.join(P, "model")), P
STABLE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avion")); q = os.path.realpath(P)      # la version stable ne recoit jamais rien, quelle que soit l'ecriture du chemin
while True:
    if os.path.exists(STABLE) and os.path.exists(q) and os.path.samefile(q, STABLE): sys.exit("ECHEC  %s mene a la version stable : interdit" % P)
    if os.path.dirname(q) == q: break
    q = os.path.dirname(q)


def comps(t):
    """composants des comportements : {nom: texte sans commentaires ni blancs}"""
    u = re.sub(r"(?s)<!--.*?-->", "", t); k = u.find("<CompileBehaviors"); return {m.group(1): re.sub(r"\\s+", " ", m.group(0)).strip() for m in re.finditer(r'(?ms)^\\t\\t<Component ID="(\\w+)"[^>]*?(?:/>|>.*?^\\t\\t</Component>)', u[k:] if k >= 0 else "")}


'''),
('else: lods = lambda s:', '''else:
            a, b = comps(v), comps(t); q = sorted(n for n in b if a.get(n) != b[n])
            if q: print("A VOIR %s : comportements de la source pas repris (le .xml en service est garde ; comportements=neufs les prend) : %s" % (m, ", ".join(q)))
            lods = lambda s:'''),
])

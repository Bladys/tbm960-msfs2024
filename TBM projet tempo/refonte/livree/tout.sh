# Livree Raystudio N530VX : la commande unique, a lancer quand les modeles ET texture.NOIR_INTEGRAL sont definitifs.
#   bash "/h/TBM 980/TBM 960/TBM projet tempo/refonte/livree/tout.sh"            fait la livree dans refonte/livree/sortie et la controle ; ne touche pas au projet
#   bash "/h/TBM 980/TBM 960/TBM projet tempo/refonte/livree/tout.sh" pose       remet d'abord CONE et HELICE de CONE_NOIR dans NOIR_INTEGRAL s'ils different, fait la livree, la pose dans refonte/avion/projet (liens durs rompus) et verifie la pose
#   ajouter « depuis=3 » pour reprendre a l'etape 3 apres un arret (les etapes d'avant doivent avoir reussi)
#   ajouter « sans_vues » pour sauter la planche avant / apres
#   ajouter « alertes_vues » pour poser malgre des alertes, une fois lues : une ALERTE dit qu'une reprise, une etiquette ou un decor n'a pas trouve sa piece. Sans ce mot, une alerte interdit la pose et la commande finit en echec
# Variables admises : TBM_PROJET (autre projet), RS_SORTIE, RS_TRAVAIL, RS_COTE (dossier ou l'ancien CONE et l'ancienne HELICE du noir integral sont mis de cote). Une etape en echec arrete tout. Chaque etape attend d'elle-meme la fin d'un essai dans le jeu et de la memoire libre.
. "/h/TBM 980/TBM 960/TBM projet tempo/refonte/env.sh"; L="/h/TBM 980/TBM 960/TBM projet tempo/refonte/livree"; J="$L/journaux"; mkdir -p "$J"; cd "$L/outils" || exit 1
DEPUIS=0; POSE=0; VUES=1; for a in "$@"; do case "$a" in depuis=*) DEPUIS=${a#*=};; pose) POSE=1;; sans_vues) VUES=0;; alertes_vues) export RS_ALERTES_VUES=1;; *) echo "mot inconnu : $a"; exit 2;; esac; done
[ -n "$RS_COTE" ] || { [ -n "$TBM_PROJET" ] && RS_COTE="$(cygpath -m "$L/travail/remplaces")" || RS_COTE="H:/TBM 980/TBM 960/TBM projet tempo/refonte/assemblage/remplaces"; }      # le dossier que l'etape 5.1 de assemblage.sh regarde
fait() { local n=$1 t=$SECONDS; shift; [ "${n%%_*}" -ge "$DEPUIS" ] || { echo "== $n : deja faite, sautee"; return 0; }; echo "== $n, $(date +%H:%M:%S)"; "$PY" -X utf8 -B "$@" > "$J/$n.log" 2>&1; local c=$?; grep "^ALERTE" "$J/$n.log" | cut -c1-240; tail -${QUEUE:-3} "$J/$n.log" | cut -c1-240; [ $c = 0 ] || { echo "ECHEC a l'etape $n (code $c), journal : $J/$n.log"; exit 1; }; echo "   $((SECONDS - t)) s"; }
if [ $POSE = 1 ]; then fait 0_cone cone_noir.py cote="$RS_COTE"; else QUEUE=1 fait 0_cone cone_noir.py sec; [ "$DEPUIS" -gt 0 ] || ! grep -q "pas a jour" "$J/0_cone.log" || { echo "ECHEC : CONE et HELICE du noir integral ne sont pas ceux de CONE_NOIR. Lancer avec « pose », qui les recopie, ou cone_noir.py seul"; exit 1; }; fi
fait 1_compte compte_noeuds.py
fait 2_livree livree.py
fait 3_fichiers controle_fichiers.py; grep -q "^BON" "$J/3_fichiers.log" || { echo "ECHEC : liste, taille ou mode d'une image, voir $J/3_fichiers.log"; exit 1; }
QUEUE=60 fait 4_releve noirs.py releve sortie
if [ $VUES = 1 ]; then QUEUE=12 fait 5_vues avant_apres.py ../sortie/avant_apres.jpg; rm -f "$L"/travail/cache/*.npy; fi      # avant la pose : « avant » est la livree encore en place
if [ $POSE = 1 ]; then fait 6_pose pose.py; fait 7_repose pose.py sec; grep -q "^0 fichiers a poser" "$J/7_repose.log" || { echo "ECHEC : la pose n'est pas complete"; exit 1; }; else QUEUE=1 fait 6_pose_essai pose.py sec; echo "rien pose : relancer avec « pose »"; fi
echo "LIVREE PRETE en $SECONDS s$([ -z "$RS_ALERTES_VUES" ] || echo ", alertes admises : les relire dans $J/2_livree.log")"

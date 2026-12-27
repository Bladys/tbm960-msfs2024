# helice, de la forme au modele exporte, dans un dossier d'essai. usage : bash chaine_helice.sh <dossier de travail> [planche de cuisson : 1024 | 2048 | 4096] [etapes : wvacupfe]
#   w ecrit la scene des faces vues, v cherche les faces vues (sans Blender), a allege les pieces vues (sans Blender, quatre a la fois), c construit, u cuit, p peint, f finit (TBM960_HELICE.blend), e exporte les cinq niveaux
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; . refonte/helice_cales_tablette/outils/blj.sh; W="$1"; export ATLAS=${2:-4096}; ET=${3:-wvacupfe}; PR="$W/projet"; mkdir -p "$W/journaux" "$PR/texture" "$PR/model"; h() { echo "$1 $(date +%H:%M:%S)"; }; export LIMITE=${LIMITE:-5400}; attend() { while [ -e "$PAUSE" ]; do sleep 5; done; }
fin() { [ "$1" = 0 ] || { echo "ECHEC $2"; tail -12 "$W/journaux/$2.log" | cut -c1-400; exit 1; }; h "$2"; }
case $ET in *w*) VUES=ecrit blj "$W/journaux/scene.log" "$S/construire.py" "$W"; fin $? scene;; esac
case $ET in *v*) [ -e "$W/vus_scene.npz" ] && { attend; "$PY" -X utf8 -B "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils/voir_faces.py" "$W" > "$W/journaux/faces.log" 2>&1; fin $? faces; };; esac
case $ET in *a*) VUES=pieces blj "$W/journaux/pieces.log" "$S/construire.py" "$W"; fin $? pieces; attend; "$PY" -X utf8 -B "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils/allege_pieces.py" "$W" fils=${FILS:-4} > "$W/journaux/allege.log" 2>&1; fin $? allege; tail -1 "$W/journaux/allege.log";; esac
case $ET in *c*) blj "$W/journaux/construire.log" "$S/construire.py" "$W"; fin $? construire;; esac
case $ET in *u*) blj "$W/journaux/cuire.log" "$S/cuire.py" "$W"; fin $? cuire;; esac
case $ET in *p*) attend; "$PY" -X utf8 -B "$S/peindre.py" "$W" "$PR/texture" > "$W/journaux/peindre.log" 2>&1; fin $? peindre;; esac
case $ET in *f*) blj "$W/journaux/finaliser.log" "$S/finaliser.py" "$W" "$PR"; fin $? finaliser;; esac
case $ET in *e*) blj "$W/journaux/exporter.log" "$S/exporter.py" "$PR"; fin $? exporter; grep -E "LOD[0-9]|seuil|HELICE" "$W/journaux/exporter.log" | cut -c1-240 | tail -14;; esac
cd "/h/TBM 980/TBM 960"

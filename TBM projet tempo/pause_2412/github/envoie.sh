#!/bin/bash
# envoie.sh "message" : met le depot GitHub a jour (listes, fouille des donnees personnelles, ajout, enregistrement, envoi). Rien n'est supprime en local. Compter quelques minutes.
W="H:/TBM 980/TBM 960"; H="$W/TBM projet tempo/pause_2412/github"; PYV="$W/TBM projet tempo/venv/Scripts/python.exe"; cd "$H" || exit 1; m="${1:-mise a jour}"
"$PYV" -X utf8 choix.py "$W/TBM projet tempo" 600 | head -1 && "$PYV" -X utf8 fouille2.py liste || exit 1
for q in sources avion; do "$PYV" -X utf8 liste.py $q | grep fichiers | cut -c1-120; done
"$PYV" -X utf8 fouille4.py > fouille4.txt || { cat fouille4.txt; echo "ARRET : une donnee personnelle ou une cle, rien n'est envoye"; exit 1; }; head -1 fouille4.txt
for q in sources avion; do bash ajoute.sh $q || exit 1; done
"$PYV" -X utf8 enregistre3.py "$m" || exit 1
git --git-dir="$H/depot.git" -c http.postBuffer=524288000 -c core.bigFileThreshold=5m push origin main 2>&1 | tail -2; [ ${PIPESTATUS[0]} = 0 ] || { echo "ECHEC envoi : relancer"; exit 1; }
echo "FIN local $(git --git-dir="$H/depot.git" rev-parse main) en ligne $(git --git-dir="$H/depot.git" ls-remote origin refs/heads/main | cut -f1)"

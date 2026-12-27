#!/bin/bash
# envoie.sh "message" : remet a jour les listes, ajoute, enregistre et envoie, en deux envois (GitHub refuse plus de 2 Go d'un coup). Rien n'est supprime en local.
T="/h/TBM 980/TBM 960/TBM projet tempo"; W="H:/TBM 980/TBM 960"; H="$W/TBM projet tempo/pause_2412/github"; PYV="$T/venv/Scripts/python.exe"; cd "$T" || exit 1
G() { git --git-dir="$H/depot.git" --work-tree="$W" "$@"; }; m="${1:-mise a jour}"
[ "$2" = garde ] || { "$PYV" -X utf8 "$H/choix.py" "$W/TBM projet tempo" && "$PYV" -X utf8 "$H/fouille2.py"; }        # la fouille dit si une adresse mail, une cle ou un identifiant s'est glisse : lire avant d'envoyer
for q in sources avion; do
  "$PYV" -X utf8 "$H/liste.py" $q | head -1; ( cd "$W" && G add README.md .gitattributes .gitignore && G add -f --pathspec-from-file="$H/$q.lst" --pathspec-file-nul ) || { echo "ECHEC ajout $q"; exit 1; }
  G diff --cached --quiet || G commit -q -m "$m ($q)" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" || { echo "ECHEC enregistrement $q"; exit 1; }
  [ -z "$SANS_ENVOI" ] && { G push -u origin main 2>&1 | tail -3; [ ${PIPESTATUS[0]} = 0 ] || { echo "ECHEC envoi $q"; exit 1; }; }
done; G log --oneline | head -3

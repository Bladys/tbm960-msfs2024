#!/bin/bash
# pousse.sh <adresse du depot> : envoie les enregistrements de commits.txt l'un apres l'autre ; relancable, ce qui est deja en ligne n'est pas renvoye
W="H:/TBM 980/TBM 960"; H="$W/TBM projet tempo/pause_2412/github"; cd "$W" || exit 1; J="$H/pousse.txt"; : > "$J"
G() { git --git-dir="$H/depot.git" --work-tree="$W" -c http.postBuffer=524288000 -c core.bigFileThreshold=5m -c pack.threads=6 "$@"; }
G remote get-url origin > /dev/null 2>&1 && G remote set-url origin "$1" || G remote add origin "$1"
n=$(grep -c . "$H/commits.txt"); i=0
while read -r c; do c="${c%$'\r'}"; i=$((i+1)); echo "envoi $i sur $n, $(date +%T)" | tee -a "$J"
  for e in 1 2 3; do G push --progress origin "$c:refs/heads/main" && ok=1 && break; ok=0; echo "nouvel essai $e" | tee -a "$J"; sleep 5; done
  [ "$ok" = 1 ] || { echo "ECHEC envoi $i" | tee -a "$J"; exit 1; }
done < "$H/commits.txt"
G fetch -q origin && G branch -q --set-upstream-to=origin/main main; echo "FIN $(date +%T) local $(G rev-parse main) en ligne $(G ls-remote origin refs/heads/main | cut -f1)" | tee -a "$J"

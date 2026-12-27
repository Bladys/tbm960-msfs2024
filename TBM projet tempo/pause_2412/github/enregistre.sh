#!/bin/bash
# enregistre.sh <identifiant GitHub> <numero GitHub> : fait les deux enregistrements (sources, puis avion) a partir des index deja remplis par ajoute.sh. N'envoie rien.
W="H:/TBM 980/TBM 960"; H="$W/TBM projet tempo/pause_2412/github"; cd "/h/TBM 980/TBM 960" || exit 1; [ -n "$2" ] || { echo "identifiant et numero obligatoires"; exit 1; }
G() { git --git-dir="$H/depot.git" --work-tree="$W" "$@"; }; G config user.name "$1"; G config user.email "$2+$1@users.noreply.github.com"; fin="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
export GIT_INDEX_FILE="$H/index_sources"; G add README.md .gitattributes .gitignore && t=$(G write-tree) && c1=$(G commit-tree "$t" -m "Sources du TBM 960 : scripts, notes et fichiers Blender" -m "$fin") || { echo ECHEC sources; exit 1; }
cp "$H/index_sources" "$H/index_tout"; export GIT_INDEX_FILE="$H/index_tout"; GIT_INDEX_FILE="$H/index_avion" G ls-files -s -z | G update-index -z --index-info && t=$(G write-tree) && c2=$(G commit-tree "$t" -p "$c1" -m "Avion assemble, copie 8" -m "$fin") || { echo ECHEC avion; exit 1; }
G update-ref refs/heads/main "$c2"; cp "$H/index_tout" "$H/depot.git/index"; echo "sources $c1"; echo "avion $c2"; echo "$(G ls-tree -r --name-only main | wc -l) fichiers enregistres"

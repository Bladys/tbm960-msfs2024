#!/bin/bash
# ajoute.sh sources|avion : met la liste dans son propre index, puis compare le nombre de fichiers. Rien n'est envoye.
W="H:/TBM 980/TBM 960"; H="$W/TBM projet tempo/pause_2412/github"; PYV="$W/TBM projet tempo/venv/Scripts/python.exe"; export GIT_INDEX_FILE="$H/index_$1"; cd "/h/TBM 980/TBM 960" || exit 1
G() { git --git-dir="$H/depot.git" --work-tree="$W" "$@"; }
G add -f --pathspec-from-file="$H/$1.lst" --pathspec-file-nul 2> "$H/ajoute_$1.txt"; c=$?; G ls-files -z | "$PYV" -c "import sys; L=set(open(sys.argv[1],'rb').read().split(b'\0')); sys.stdout.buffer.write(b'\0'.join(p for p in sys.stdin.buffer.read().split(b'\0') if p and p not in L))" "$H/$1.lst" > "$H/retire_$1.lst"      # ce qui n'est plus dans la liste sort du depot (jamais du disque)
[ -s "$H/retire_$1.lst" ] && G rm -q --cached --pathspec-from-file="$H/retire_$1.lst" --pathspec-file-nul; n=$(G ls-files | wc -l); v=$(tr '\0' '\n' < "$H/$1.lst" | grep -c .)
echo "$1 : code $c, $n fichiers dans le depot sur $v attendus, $(date +%T)"; [ $c = 0 ] && [ "$n" = "$v" ] && echo "$1 COMPLET" || { echo "$1 INCOMPLET"; tail -3 "$H/ajoute_$1.txt" | cut -c1-200; exit 1; }

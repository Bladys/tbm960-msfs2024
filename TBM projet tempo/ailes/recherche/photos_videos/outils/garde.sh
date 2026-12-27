# garde.sh <fichier webfetch> <nom clair> <url> : copie et note la source
D="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos"
T="C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results"
cp "$T/$1" "$D/$2" && printf '%s\t%s\n' "$2" "$3" >> "$D/sources.tsv"

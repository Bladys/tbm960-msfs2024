# cmp.sh fichier.blend vues... : rendus puis planches photo contre rendu
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; cd $SP/fuselage/travail/vitrage; N=$1; shift; L=$(echo "$@" | tr ' ' ','); bash voir.sh $N photos=$L > vues/log.txt 2>&1; for v in "$@"; do "$SP/venv/Scripts/python.exe" sup.py $v vues/c_$v.jpg cote >> vues/log.txt; done; grep -c RENDU vues/log.txt

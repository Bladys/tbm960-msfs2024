# passe_poses.sh fichier duree : ecrit une pose toutes les <duree> s dans camera.txt, suivie par Camera.exe
cd "/h/TBM 980/TBM 960/TBM projet tempo/enregistreur"; n=$(grep -c "^pose" "$1"); head -1 "$1" > camera.txt; (timeout $((n * $2 + 14)) ./Camera.exe suit camera.txt > camera_journal.txt 2>&1 &)
sleep 3; D=$(date +%s%N); k=0; grep "^pose" "$1" | while read -r l; do echo "$l" > camera.txt; k=$((k+1)); while [ $(( ($(date +%s%N) - D) / 1000000 )) -lt $((k * $2 * 1000)) ]; do sleep 0.1; done; done

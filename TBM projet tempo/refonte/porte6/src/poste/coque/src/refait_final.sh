# refait_final.sh : bash src/poste/coque/src/refait_final.sh  (depuis refonte/porte6, apres . refonte/env.sh) : pieds -> atlas -> coque_final.blend
PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"; Tq="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6"
"$PY" -X utf8 src/poste/coque/src/pieds_forme.py && "$PY" -X utf8 src/poste/coque/src/pieds_pose.py && LIMITE=600 bl "$Tq/src/poste/coque/src/final_blend.py" && LIMITE=400 bl "$Tq/src/poste/outils/lit.py" "$Tq/src/poste/coque/sortie/coque_final.blend" "$Tq/src/poste/coque/final_neuf.npz"

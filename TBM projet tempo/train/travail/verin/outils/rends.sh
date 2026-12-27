# rendus cales : bash rends.sh pl|an|hl  [vues]
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=verin
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
V="${2:-lh1,lh3,lh4,rh1,rh2,rh3}"; S="seul=ATTACHE_G,ATTACHE_PLATINES,ATTACHE_ROTULES,ATTACHE_PALIERS"; C=""
[ "$1" = pl ] && C="cale=platine"; [ "$1" = hl ] && V=hl && S="seul=VERIN_CORPS,VERIN_TIGE"
"$B52" $O --python "$W/train/travail/verin/outils/voir_cale.py" -- "$W/train/travail/$M/$M.blend" "$W/train/travail/$M/vues" vues=$V $C $S < /dev/null 2>&1 | grep -i "error\|Traceback" 

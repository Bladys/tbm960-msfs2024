# rend les deux gros plans du noeud et compose les planches photo / rendu : bash gp.sh
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
"$B52" $O --python "$W/train/travail/verin/outils/voir_cale.py" -- "$W/train/travail/verin/verin.blend" "$W/train/travail/verin/vues" vues=gp_rh,gp_lh seul=ATTACHE_G,ATTACHE_PLATINES,ATTACHE_ROTULES,ATTACHE_PALIERS cache=_D < /dev/null 2>&1 | grep -i "error\|Traceback"
for v in rh lh; do "$SP/venv/Scripts/python.exe" "$SP/train/travail/verin/outils/planche_gp.py" $v gp2_$v.jpg 0,0,950,712; done
"$SP/venv/Scripts/python.exe" -c "
from PIL import Image
B='$W/train/travail/verin/vues/'
for v in ('rh','lh'):
    im=Image.open(B+'gp2_%s.jpg'%v); w=(im.width-12)//3; h=im.height; b=(int(w*.13),int(h*.02),int(w*.93),int(h*.88)); a=im.crop((0,0,w,h)).crop(b); c=im.crop((2*w+12,0,im.width,h)).crop(b); o=Image.new('RGB',(2*a.width+6,a.height)); o.paste(a,(0,0)); o.paste(c,(a.width+6,0)); o.save(B+'gp3_%s.jpg'%v,quality=91)"

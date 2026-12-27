# voir_train.py avec mes propres cadrages de la photo « aopa » (fichier mes_vues.json) ; meme code, meme lumiere
import os,sys
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; s=open(W+"/train/src/voir_train.py",encoding="utf-8").read()
a='ICI = os.path.dirname(os.path.abspath(__file__))'; assert a in s; s=s.replace(a,'ICI = "%s/train/src"'%W)
b='(os.path.join(TR, f))) for f in ("cameras.json", "vues.json")'; assert b in s; s=s.replace(b,'(os.path.join(TR, f))) for f in ("cameras.json", "travail/phare/outils/mes_vues.json")')
b='W, H = 1172, 938'; assert b in s; s=s.replace(b,'W, H = int(Q.get("taille",1172)), int(int(Q.get("taille",1172))*q["h"]/q["w"])')
exec(compile(s,"voir_phare","exec"))

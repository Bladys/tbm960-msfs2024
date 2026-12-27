"""voir_fus.py avec mes deux vues de face en plus (liste locale des photos)"""
import sys, os
SRC="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/voir_fus.py"; s=open(SRC,encoding="utf8").read(); ici=os.path.dirname(os.path.abspath(__file__))
s=s.replace('os.path.join(ICI, "photos_fus.json")', repr(ici.replace("\\","/")+"/photos_vitrage.json")); __file__=SRC; exec(compile(s,SRC,"exec"))

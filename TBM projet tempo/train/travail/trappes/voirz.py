# -*- coding: utf-8 -*-
"""voirz.py : camera 3l95vt reajustee, zone agrandie. -- <blend> <dossier> photos=3l95vt cache=... | zones=x0:y0:x1:y1:zoom:nom,... (pixels de 3l95vt)"""
import sys
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; T=W+"travail/trappes/"
Z=[a for a in sys.argv if a.startswith("zones=")][0]; sys.argv.remove(Z)
if not any(a.startswith("ech=") for a in sys.argv): sys.argv.append("ech=1")
exec(compile(open(T+"voirc.py",encoding="utf-8").read(),T+"voirc.py","exec"),globals())
SC.cycles.samples=64; r=SC.render
for z in Z[6:].split(","):
    x0,y0,x1,y1,k,nom=z.split(":"); x0,y0,x1,y1,k=map(float,(x0,y0,x1,y1,k)); r.use_border=True; r.use_crop_to_border=True
    r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/1172,x1/1172,1-y1/938,1-y0/938
    rend(OUT+"/"+nom+".png",int(1172*k),int(938*k))

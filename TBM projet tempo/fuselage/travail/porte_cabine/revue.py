# chaque objet seul, deux vues ; vues/rev_<n>_<NOM>_{a,b}.png
import sys, os
SRC="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/"
t=open(SRC+"voir_fus.py",encoding="utf-8").read(); t=t[:t.index("pose(ETAT)\nTYPES")]; __file__=SRC+"voir_fus.py"; exec(compile(t,__file__,"exec"))
pose(ETAT); noms=Q.get("noms","").split(",") if Q.get("noms") else None; k=0
L=[o for o in PIECES if o.name.startswith("PC_") and (noms is None or any(o.name==n for n in noms))]; L.sort(key=lambda o:o.name)
import re
for o in L:
    for q in PIECES: q.hide_render = q is not o
    v=np.array([o.matrix_world@x.co for x in o.data.vertices])/IN; H=np.stack([v[:,0],v[:,2],-v[:,1]],1); lo,hi=H.min(0),H.max(0); c=(lo+hi)/2; 
    for s,d in (("a",(.80,.22,.56)),("b",(-.80,.22,.56))):
        d=np.array(d); d=d/np.linalg.norm(d); x=np.cross((0,1,0),d); x/=np.linalg.norm(x); y=np.cross(d,x); u=(H-c)@x; w=(H-c)@y; cc=c+x*(u.max()+u.min())/2+y*(w.max()+w.min())/2; la=max(u.max()-u.min(),(w.max()-w.min())/.72)*1.10
        vue("rev_%s_%s"%(o.name,s),cc,d,la,ratio=.72)

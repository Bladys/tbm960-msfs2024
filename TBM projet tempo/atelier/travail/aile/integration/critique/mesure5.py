# -*- coding: utf-8 -*-
import bpy,sys,json
sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun')
import chemin, famille as FA, numpy as np, mouvement as K
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def H(n):
    o=bpy.data.objects[n]; m=np.array(o.matrix_world); c=np.zeros(3*len(o.data.vertices)); o.data.vertices.foreach_get("co",c); c=c.reshape(-1,3)@m[:3,:3].T+m[:3,3]; return np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
for n in ("PORTE_BASSE_PANNEAU","PORTE_BASSE_CAISSON"):
    if n not in bpy.data.objects: continue
    v=H(n); print(n,"x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f"%(v[:,0].min(),v[:,0].max(),v[:,1].min(),v[:,1].max(),v[:,2].min(),v[:,2].max()))
    # contour convexe par morceaux : point le plus bas pour chaque a, bord avant et arriere pour chaque y
    print("  bas du panneau :",[(a,round(v[abs(v[:,2]-a)<.5][:,1].min(),2)) for a in (-153.4,-155,-158,-161,-164,-167,-169,-170.1) if (abs(v[:,2]-a)<.5).any()])
    print("  bord avant    :",[(y,round(v[abs(v[:,1]-y)<.4][:,2].max(),2)) for y in (-55.8,-54,-51.7,-49.2,-47.5) if (abs(v[:,1]-y)<.4).any()])
    print("  bord arriere  :",[(y,round(v[abs(v[:,1]-y)<.4][:,2].min(),2)) for y in (-56.7,-54.5,-52.6,-50.1,-47.9,-46,-44.3) if (abs(v[:,1]-y)<.4).any()])
print("faits (D-FBNV, jambe detendue) : avant -153.4/-55.8 -152.5/-54.0 -151.9/-51.7 -151.9/-49.2 -152.3/-47.5 ; arriere -170.1/-56.7 -170.8/-54.5 -171.2/-52.6 -171.0/-50.1 -170.6/-47.9 -169.9/-46.0 creux -168.6/-44.3")
v=H("ROUEP_PNEU") if "ROUEP_PNEU" in bpy.data.objects else None
if v is not None: print("pneu y %.2f..%.2f a %.2f..%.2f"%(v[:,1].min(),v[:,1].max(),v[:,2].min(),v[:,2].max()))
for am in (0,.8,.95,1): R=np.array(K.etat(amorti=am)["COULISSE"],float); print("amorti",am,"levee de la coulisse %.2f in"%((R@np.array([80,-50,-160,1]))[1]+50))

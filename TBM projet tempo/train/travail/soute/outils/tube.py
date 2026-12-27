# passage du tube a ressort dans le passe-cloison, tous braquages et tous etats de rentree : centre et rayon dans trois plans, et jeu avec la levre
import bpy, sys, numpy as np
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import cotes_train as K
from pieces_train_soute import X_TR,Y_TR,PASSE,fond
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); IN=.0254; o=bpy.data.objects["DIR_TUBE_RESSORT"]; me=o.data; B=np.array(o.matrix_world); c=np.array([v.co for v in me.vertices])@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.array([tuple(x.vertices) for x in me.loop_triangles]); print("passe",PASSE,"trou",X_TR,Y_TR,"os",o["os"])
def coupe(d,a0):
    T=d[t]; s=T[:,:,2]-a0; m=(s.min(1)<0)&(s.max(1)>0); L=[]
    for q,h in zip(T[m],s[m]):
        for i,j in ((0,1),(1,2),(2,0)):
            if h[i]*h[j]<0: k=h[i]/(h[i]-h[j]); L.append((q[i]+k*(q[j]-q[i]))[:2])
    return np.array(L)
for nom,e in [("braq %+d"%b,(1,0,b,0)) for b in range(-28,29,7)]+[("comp %+d"%b,(1,K.ECRASEMENT,b,0)) for b in (-28,0,28)]+[("det %+d"%b,(1,-K.DETENTE,b,0)) for b in (-28,0,28)]+[("sortie %.2f"%k,(k,None,0,0)) for k in (.75,.5,.25,.1,0)]:
    R=np.array(K.etat(*e)[o["os"]]); d=c@R[:3,:3].T+R[:3,3]; T=[]
    for a0 in (-91.75,-91.9,-92.05):
        L=coupe(d,a0)
        if len(L): T.append("a %.2f x %.2f..%.2f y %.2f..%.2f"%(a0,L[:,0].min(),L[:,0].max(),L[:,1].min(),L[:,1].max()))
    print("%-12s"%nom," | ".join(T))

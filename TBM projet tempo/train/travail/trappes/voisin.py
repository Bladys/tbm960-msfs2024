import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np, cotes_train as K
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); IN=.0254
def co(n):
    o=bpy.data.objects[n]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; return np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
p0,o=np.array(K.AXE_VERIN),np.array(K.VERIN_AR); d=(p0-o)/np.linalg.norm(p0-o); c=co("VERIN_CORPS_FUT"); s=(c-o)@d; r=np.linalg.norm(c-o-s[:,None]*d,axis=1)
print("V longueur sortie",np.linalg.norm(p0-o))
for a in np.arange(-2,14,.5):
    m=(s>=a)&(s<a+.5)
    if m.any(): print("V s %.1f..%.1f  rayon max %.3f (n %d)"%(a,a+.5,r[m].max(),m.sum()))
M=K.etat(0,None,0,0); T=co("TRAPPE_BIELLE_D"); H=(np.c_[T,np.ones(len(T))]@M["BIELLE_PORTE_D"].T)[:,:3]; iv=np.linalg.inv(M["VERIN_CORPS"]); Q=(np.c_[H,np.ones(len(H))]@iv.T)[:,:3]; s=(Q-o)@d; r=np.linalg.norm(Q-o-s[:,None]*d,axis=1); i=np.argsort(r)[:400:40]
for j in i: print("V bielle D : s %.2f distance a l'axe du verin %.3f  H %s"%(s[j],r[j],H[j].round(2)))
c=co("ATTACHE_PLATINES"); m=(np.abs(c[:,0])<4.2)&(c[:,1]>-17.2)&(c[:,1]<-14.8)
print("V platines pres de l'arbre : x",c[m][:,0].min().round(2),c[m][:,0].max().round(2)," y",c[m][:,1].min().round(2),c[m][:,1].max().round(2)," a",c[m][:,2].min().round(2),c[m][:,2].max().round(2))

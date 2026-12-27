import sys
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np, cotes_train as K
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
o_=np.array(K.VERIN_AR); d=np.array(K.AXE_VERIN)-o_; d/=np.linalg.norm(d)
for n in ("VERIN_CORPS_FUT","VERIN_OEIL","VERIN_PALIER_AR","VERIN_VISSERIE","VERIN_CONTACTS","VERIN_TUYAUX"):
    o=bpy.data.objects[n]; me=o.data; q=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",q); q=q.reshape(-1,3); q=np.stack([q[:,0],q[:,2],-q[:,1]],1)/IN; z=(q-o_)@d; r=np.linalg.norm(q-o_-np.outer(z,d),axis=1); print("RAY",n,o.get("os"),"z %.2f a %.2f"%(z.min(),z.max()))
    if n in A[1].split(","):
        for a in np.arange(np.floor(z.min()),z.max(),.5):
            k=(z>=a)&(z<a+.5)
            if k.any(): print("RAY    z %.1f a %.1f : r max %.3f, r median %.3f (%d)"%(a,a+.5,r[k].max(),np.median(r[k]),k.sum()))
# etat rentre : ou est le point le plus proche
M=K.etat(0,None,0,0); c=-1; a=K._pt(K.m_porte(c,K.angle_porte(c,K.COURSE_ARBRE)),K.accroche(c)); b=K._bout(c,K.COURSE_ARBRE); p1=K._pt(K.rx(K.RENTREE,K.PIVOT),K.AXE_VERIN); w=(p1-o_)/np.linalg.norm(p1-o_)
for t in np.linspace(0,1,21):
    p=a+(b-a)*t; z=(p-o_)@w; print("RAY  bielle %.2f : distance a l'axe du verin %.3f, z verin %.2f"%(t*np.linalg.norm(b-a),np.linalg.norm(p-o_-z*w),z))

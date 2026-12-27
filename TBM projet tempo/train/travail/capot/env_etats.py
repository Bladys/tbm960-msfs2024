# blender --background --python env_etats.py -- <joint.blend> <sortie.npz> NOM1,NOM2… : nuage de points (sommets + aretes) de chaque piece dans tous les etats du train, repere H
import sys
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np, cotes_train as K
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; D={}
E=[(k,None,0,0) for k in np.r_[np.linspace(1,.1,37),np.linspace(.1,0,21)]]+[(1,-K.DETENTE,0,0),(1,K.ECRASEMENT,0,0)]+[(1,None,b,0) for b in range(-28,29,2)]+[(1,K.ECRASEMENT,b,0) for b in range(-28,29,4)]
def points(v,t,pas=.3):
    P=v[t]; out=[v]
    for i,j in ((0,1),(1,2),(2,0)):
        a,b=P[:,i],P[:,j]; n=np.clip(np.ceil(np.linalg.norm(b-a,axis=1)/pas).astype(int),1,40)
        for k in np.unique(n):
            if k>1: q=n==k; out.append((a[q][:,None]+(b[q]-a[q])[:,None]*(np.arange(1,k)/k)[None,:,None]).reshape(-1,3))
    return np.unique(np.round(np.vstack(out),3),axis=0)
for nom in A[2].split(","):
    o=bpy.data.objects[nom]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); p=points(c,t.reshape(-1,3)); os_=o.get("os","FIXE") if o.get("os") in K.GROUPES else "FIXE"; Q=[]
    for et in (E if os_!="FIXE" else E[:1]):
        M=K.etat(*et)[os_] if os_!="FIXE" else np.eye(4); Q.append((p@M[:3,:3].T+M[:3,3]).astype(np.float32))
    D[nom]=np.stack(Q); print("ENV",nom,os_,D[nom].shape,D[nom].reshape(-1,3).min(0).round(2),D[nom].reshape(-1,3).max(0).round(2))
np.savez_compressed(A[1],**D)

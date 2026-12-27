# place prise par le verin a travers la cloison : pour chaque x, hauteur maximale des surfaces du verin entre deux plans a, sur tout le relevage
import sys
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy, numpy as np
import cotes_train as K
IN=.0254; bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); a0,a1=-75.40,-74.60; H={}
for o in bpy.data.objects:
    if o.type!="MESH" or o.get("os") not in ("VERIN_CORPS","VERIN_TIGE"): continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.array([list(q.vertices) for q in me.loop_triangles])
    P=[]
    for i in t:
        a,b,d=c[i]; l=max(np.linalg.norm(b-a),np.linalg.norm(d-b),np.linalg.norm(a-d)); n=max(1,int(np.ceil(l/.07)))
        for x in range(n+1):
            for y in range(n+1-x): P.append(a+(b-a)*x/n+(d-a)*y/n)
    P=np.array(P)
    for s in np.r_[np.linspace(0,.12,25),np.linspace(.15,1,18)]:
        M=K.etat(float(s),None,0,0)[o["os"]]; w=P@M[:3,:3].T+M[:3,3]; w=w[(w[:,2]>a0)&(w[:,2]<a1)]
        for k,v in zip(np.floor(w[:,0]/.1).astype(int),w):
            e=H.setdefault(k,[-99,99,"",0]); 
            if v[1]>e[0]: e[0],e[2],e[3]=v[1],o.name,s
            e[1]=min(e[1],v[1])
for k in sorted(H): print("x %.1f..%.1f  haut %.2f  bas %.2f  %s a %.3f"%(k*.1,k*.1+.1,*H[k]))

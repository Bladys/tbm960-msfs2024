# place prise par la jambe et ce qu'elle porte dans l'epaisseur de la tole de recentrage gauche et droite, au cours du relevage : enveloppe en (X, Z) de la tole
import sys
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy, numpy as np
import cotes_train as K
from formes import repere
IN=.0254; bpy.ops.wm.open_mainfile(filepath=W+"/train/travail/verin/voisins/tout.blend")
p,d,x1,l,e=(6.70,-20.40,-50.20),(0,.1339,.9910),3.20,1.70,.16
for c in (1,-1):
    Mt=repere(p,d,(-1,0,0)); Mi=np.linalg.inv(Mt); H={}
    for o in bpy.data.objects:
        if o.type!="MESH" or o.get("os") not in ("JAMBE","TOURNANT","COULISSANT","AMORT_CORPS","AMORT_TIGE","COMPAS_HAUT","COMPAS_BAS"): continue
        me=o.data; v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",v); B=np.array(o.matrix_world); v=v.reshape(-1,3)@B[:3,:3].T+B[:3,3]; v=np.stack([v[:,0],v[:,2],-v[:,1]],1)/IN; v[:,0]*=c; me.calc_loop_triangles(); t=np.array([list(q.vertices) for q in me.loop_triangles]); t=t[(v[t][:,:,0].max(1)>3.0)&(v[t][:,:,0].min(1)<6.6)]
        if not len(t): continue
        P=[]
        for a,b,q in v[t]:
            n=max(1,min(30,int(np.ceil(max(np.linalg.norm(b-a),np.linalg.norm(q-b),np.linalg.norm(a-q))/.08)))); g=[(x/n,y/n) for x in range(n+1) for y in range(n+1-x)]; g=np.array(g); P.append(a+g[:,:1]*(b-a)+g[:,1:]*(q-a))
        P=np.vstack(P); P=P[(P[:,0]>3.0)&(P[:,0]<6.6)]
        for s in np.r_[np.linspace(0,.3,61),np.linspace(.32,1,30)]:
            for br in ((0,) if s<1 else (0,-28,28)):
                M=K.etat(float(s),None if s<1 else 0.,br,0)[o["os"]].copy()
                if c<0: S=np.diag([-1.,1,1,1]); M=S@M@S
                w=P@M[:3,:3].T+M[:3,3]; q=w@Mi[:3,:3].T+Mi[:3,3]; k=(q[:,0]>-.4)&(q[:,0]<3.6)&(q[:,2]>-.06)&(q[:,2]<l+.06)&(q[:,1]>-.05)&(q[:,1]<e+.05); q=q[k]
                for X,Y,Z in q:
                    b=int(X/.1); h=H.setdefault((o.name,b),[9,-9,s,s,9,-9])
                    if Z<h[0]: h[0],h[2]=Z,s
                    if Z>h[1]: h[1],h[3]=Z,s
                    h[4]=min(h[4],Y); h[5]=max(h[5],Y)
    print("cote","gauche" if c>0 else "droit")
    for k in sorted(H): print("  %-22s |x| %.2f..%.2f  Z %.2f (s %.3f) a %.2f (s %.3f)  Y %.2f..%.2f"%(k[0],6.70-k[1]*.1-.1,6.70-k[1]*.1,H[k][0],H[k][2],H[k][1],H[k][3],H[k][4],H[k][5]))

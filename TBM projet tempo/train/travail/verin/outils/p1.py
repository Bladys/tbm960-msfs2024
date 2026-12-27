# ou passent les petits leviers des trappes par rapport au gros axe P1 et a la platine : pour chaque etat, points des pieces de l'arbre proches de l'axe de P1
import sys
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy, numpy as np, math
import cotes_train as K, pieces_train_verin as PV
IN=.0254; bpy.ops.wm.open_mainfile(filepath=W+"/train/travail/verin/voisins/trappes.blend"); L={}
for o in bpy.data.objects:
    if o.type!="MESH" or o.get("os")!="ARBRE_PORTES": continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.array([list(q.vertices) for q in me.loop_triangles]); L[o.name]=(c,t)
P1=PV.pt(PV.MP,-.19,PV.V_AX,PV.W1); P2=PV.pt(PV.MP,-.21,PV.V_AX,PV.W3); sh=np.array(K.ARBRE)
print("VT %.3f V_AX %.3f XT %.3f"%(PV.VT,PV.V_AX,PV.XT),"P1",np.round(P1,3),"rel",np.round(P1[1:]-sh[1:],3),"P2 rel",np.round(P2[1:]-sh[1:],3)); print("A1",np.round(PV.A1,3),"L",PV.LA)
print("course",K.COURSE,"repos",K._REPOS)
for s in (1,.2,.15,.12,.1,.08,.06,.05,.04,.03,.02,.01,0):
    sg=K.angle_arbre(K.angle_jambe(s)); M=K.etat(s,None,0,0)["ARBRE_PORTES"]; out=[]
    for n,(c,t) in L.items():
        w=c@M[:3,:3].T+M[:3,3]; q=w[t].mean(1); q=np.vstack([w,q]); k=(abs(q[:,0])>3.40)&(abs(q[:,0])<4.4); r=np.hypot(q[:,1]-P1[1],q[:,2]-P1[2]); r[~k]=9; i=r.argmin()
        if r[i]<.6: out.append("%s %.2f en x %.2f"%(n,r[i],q[i,0]))
    print("sortie %.2f arbre %.1f"%(s,sg),out)
c,t=L["TRAPPE_BOULONS"]; k=(abs(c[:,0])>3.40)&(c[:,0]>0); q=c[k]-sh; r=np.hypot(q[:,1],q[:,2]); a=np.degrees(np.arctan2(q[:,2],-q[:,1]))
for A in range(-180,180,15):
    m=(a>=A)&(a<A+15)
    if m.any(): print("angle %4d..: r max %.2f, x %.2f a %.2f"%(A,r[m].max(),q[m][r[m].argmax(),0],q[m][:,0].max()))

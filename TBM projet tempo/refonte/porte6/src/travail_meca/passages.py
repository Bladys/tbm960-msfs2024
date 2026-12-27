"""bl passages.py [croise] : pieces mobiles contre fixes, animation de 0 a 1 ; croisements de triangles (BVH) et plus petites distances ; prise des penes ; penes contre leur porte"""
import bpy,sys,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
from mathutils.bvhtree import BVHTree; from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
bpy.ops.wm.open_mainfile(filepath=T+"refonte/porte6/sortie/mecanisme_essai.blend"); import pieces6_mecanisme as Z, mouvement_fus as KM, peau as K; Z.applique_mouvement(); P=[]
def lit(o):
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3); c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); return c,t.reshape(-1,3)
for o in bpy.data.objects:
    if o.type=="MESH": P.append((o.name,o["os"])+lit(o))
z=np.load(T+"refonte/porte6/src/travail_meca/voisins.npz"); V=[]
for k in z.files:
    n,g,m=k.split("|")
    if n in("PP_PEAU","PP_BRAS","PP_BRAS_NEZ","PP_BRAS_PLAQUES","PP_POCHES","PP_BOSSAGES","PP_POCHES_VIS","PEAU_AV_G","PEAU_AV_V","VITRE_PILOTE","VITRE_PILOTE_JOINT","VITRE_PB_CADRE_INT","VITRE_PB_G") or m=="escalier" and n.startswith("MP_"):
        c=z[k].reshape(-1,3).astype(float); P.append((n+"*",g,c,np.arange(len(c)).reshape(-1,3)))
if "sans_panneaux" not in A:
    with bpy.data.libraries.load(T+"refonte/porte6/sortie/pieces6_porte.blend") as (a,b): b.objects=[n for n in a.objects if not n.endswith("_D")]
    for o in b.objects:
        if o.type=="MESH": P.append((o.name+"*",o.get("groupe","PORTE_PILOTE"))+lit(o))
AT=set(); VU={}; DM={}
TT=[0,.05,.1,.14]+[round(.14+.52*x,3) for x in np.linspace(.03,1,28)]+[.72,.78,.84,.92,1]
# le mouvement est adouci : pas fins au debut de la course
fj=[x for x in P if x[0]=="PP_FOND_JOINT"][0]; af=BVHTree.FromPolygons(fj[2].tolist(),fj[3].tolist()); print("PP_FOND_JOINT contre tout le reste, porte fermee, plus petite distance de ses sommets :")
for x in P:
    if x is fj or (np.minimum(fj[2].max(0),x[2].max(0))<np.maximum(fj[2].min(0),x[2].min(0))-.2).any(): continue
    ar_=BVHTree.FromPolygons(x[2].tolist(),x[3].tolist()); dd=min((ar_.find_nearest(v,1.)[3] or 9)*25.4 for v in fj[2].tolist()); oo=af.overlap(ar_); q=np.array([fj[2][fj[3][i]].mean(0) for i,_ in oo]) if oo else None; print("   %-22s %-14s %6.2f mm, %d croisements"%(x[0],x[1],dd,len(oo)),"" if q is None else (q.min(0).round(1),q.max(0).round(1)))
print("meme groupe, mes pieces contre celles de pieces6_porte :"); ab={}
for x in P:
    for y in P:
        if x[0].endswith("*") or not y[0].endswith("*") or x[1]!=y[1] and not (x[1].startswith("PP_PENE") and y[1]=="PORTE_PILOTE") or y[0].startswith(("PEAU","VITRE","MP_","PP_PEAU","PP_BRAS","PP_POCH","PP_BOSS")): continue
        for w in(x,y):
            if w[0] not in ab: ab[w[0]]=BVHTree.FromPolygons(w[2].tolist(),w[3].tolist())
        o=ab[x[0]].overlap(ab[y[0]])
        if o: q=np.array([y[2][y[3][k]].mean(0) for _,k in o]); print("   ",x[0],y[0],len(o),q.min(0).round(1),q.max(0).round(1))
pt=lambda M,c: c@M[:3,:3].T+M[:3,3]
for t in sorted(TT):
    M=KM.etat(pilote=t); B=[]
    for n,g,c,tr in P: C=pt(M[g],c) if g in M else c; B.append((C,C.min(0),C.max(0)))
    arb={}
    def ar(i):
        if i not in arb: arb[i]=BVHTree.FromPolygons(B[i][0].tolist(),P[i][3].tolist())
        return arb[i]
    for i in range(len(P)):
        for j in range(i+1,len(P)):
            if P[i][1]==P[j][1] or P[i][0].endswith("*") and P[j][0].endswith("*"): continue
            if t in (0,.05,.1,.14) or .14<t<.45:
                a_,b_=(i,j) if P[i][1]!="FUSELAGE" else (j,i)
                if P[a_][1]!="FUSELAGE" and P[b_][1]=="FUSELAGE" and not P[a_][0].startswith("PP_CORDON") and not (np.minimum(B[a_][2],B[b_][2])<np.maximum(B[a_][1],B[b_][1])-.4).any():
                    C=B[a_][0]; m_=((C>B[b_][1]-.4)&(C<B[b_][2]+.4)).all(1); C=C[m_][::2]; arbre=ar(b_); d=min(((arbre.find_nearest(c,.6)[3] or 9)*25.4 for c in C.tolist()),default=99); k_=(P[a_][0],P[b_][0]); DM[k_]=min(DM.get(k_,(99,0)),(round(d,2),round(t,3)))
            if (np.minimum(B[i][2],B[j][2])<np.maximum(B[i][1],B[j][1])-.02).any(): continue
            o=ar(i).overlap(ar(j))
            if o:
                k=(P[i][0],P[j][0]); w=1 if k[1].startswith(("PP_PENE","PP_CORDON")) else 0; w=0 if k[0].startswith(("PP_PENE","PP_CORDON")) else w; ij=(i,j)[w]; ou=(j,i)[w]; C=B[ou][0]; q=np.array([C[P[ou][3][ab[1-w]]].mean(0) for ab in o])
                if k[w].startswith("PP_CORDON"):          # attaches : voulues a moins de 12 mm
                    a_,b_=Z.MV.TIGE if k[w]=="PP_CORDON_BAS" else Z.MV.CORDON; b_=pt(M["PORTE_PILOTE"],np.array(b_)); q=q[np.minimum(np.linalg.norm(q-a_,axis=1),np.linalg.norm(q-b_,axis=1))>.47]
                    if not len(q): AT.add(k); continue
                VU.setdefault(k,[]).append((round(t,3),len(o),q.mean(0).round(1).tolist()))
                kk=next((x for x in k if x.startswith("PP_PENE")),None)
                if kk and (len(VU[k])==1 or t==1): r=(np.c_[q,np.ones(len(q))]@np.linalg.inv(M["PORTE_PILOTE"]@Z.rep_pene(kk)).T)[:,:3]*25.4; print("   ",k,"t",round(t,3),"repere du pene, min",r.min(0).round(1),"max",r.max(0).round(1))
for k,v in sorted(VU.items()): print("CROISE %-20s %-20s"%k, "t %s..%s"%(v[0][0],v[-1][0]),"n max",max(x[1] for x in v), "en",v[0][2], "a t",v[0][0],"|",v[-1][2])
print("couples qui se croisent :",len(VU))

print("contacts limites aux attaches (moins de 12 mm) :",sorted(AT))
print("plus petites distances mobile / fixe (mm, t), sommets :"); [print("   %-20s %-20s %6.2f a t %.3f"%(*k,*v)) for k,v in sorted(DM.items(),key=lambda x:x[1]) if v[0]<3 or "PP_FOND_JOINT" in k]

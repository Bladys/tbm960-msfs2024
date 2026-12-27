"""bl fentes.py : fentes visibles. Rayons tires vers la tranche (porte ouverte) et vers le cadre, depuis plusieurs distances et biais, tous les 5 mm le long du tour et 3 mm en travers ; un rayon qui ne touche rien a moins de 80 mm derriere la face est une fente. Puis porte fermee : rayons du dedans vers le jeu, sans le joint de gorge."""
import bpy,sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
import numpy as np; from mathutils.bvhtree import BVHTree; from collections import Counter
bpy.ops.wm.open_mainfile(filepath=T+"refonte/porte6/sortie/mecanisme_essai.blend"); import pieces6_mecanisme as Z
with bpy.data.libraries.load(T+"refonte/porte6/sortie/pieces6_porte.blend") as (a,b): b.objects=[n for n in a.objects if not n.endswith("_D")]
JG=[]; G={"PORTE_PILOTE":[[],[],0],"FUSELAGE":[[],[],0]}
def met(g,c,f):
    v=G[g]; v[0].append(c); v[1].append(f+v[2]); v[2]+=len(c)
for o in list(bpy.data.objects):
    if o.type!="MESH": continue
    g=o.get("os") or o.get("groupe") or "FUSELAGE"
    if g not in G: continue
    jg="JOINT_PORTE" in o.name
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3); c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); (JG.append((c,t.reshape(-1,3))) if jg else met(g,c,t.reshape(-1,3)))
z=np.load(T+"refonte/porte6/src/travail_meca/voisins.npz")
for k in z.files:
    n,g,m=k.split("|")
    if n in("PP_PEAU","PP_BRAS","PP_BRAS_PLAQUES","PP_POCHES","PP_BOSSAGES","PEAU_AV_G","PEAU_AV_V"): c=z[k].reshape(-1,3).astype(float); met(g,c,np.arange(len(c)).reshape(-1,3))
GF=[list(G["FUSELAGE"][0]),list(G["FUSELAGE"][1])]
if JG: GF[0].append(JG[0][0]); GF[1].append(JG[0][1]+G["FUSELAGE"][2])
B={g:BVHTree.FromPolygons(np.concatenate(v[0]).tolist(),np.concatenate(v[1]).tolist()) for g,v in (("PORTE_PILOTE",G["PORTE_PILOTE"]),("FUSELAGE",GF))}
def tir(arb,O,D,port): return arb.ray_cast(O.tolist(),D.tolist(),port)[3] is not None
def passe(nom,g,N_,vers,u0,u1):
    R=Counter(); n=0
    L=np.arange(0,Z.TOUR,5.); w=N_.w(L); E=N_.p(L+1,w*.5)-N_.p(L-1,w*.5); E/=np.linalg.norm(E,axis=1)[:,None]
    for f in np.linspace(0,1,16):
        u=u0+f*(w+u1-u0); P=N_.p(L,u); N=N_.n(L,np.clip(u,1,w-1)); Y=np.cross(N,E)
        for bx,by in((0,0),(.8,0),(-.8,0),(0,.8),(0,-.8)):
            D=-(N+E*bx+Y*by); D/=np.linalg.norm(D,axis=1)[:,None]
            for k in range(len(L)):
                n+=1
                if not tir(B[g],P[k]-D[k]*.55,D[k],.55+80/25.4): R[(int(L[k]//50*50),round(float(f),2),(bx,by))]+=1
    print(nom,"rayons",n,"sans rien derriere",sum(R.values())); C=Counter(); [C.update({k[0]:v}) for k,v in R.items()]; print("   par l :",sorted(C.items())); print("   ",Counter(k[1] for k in R.elements()))
passe("tranche","PORTE_PILOTE",Z.TR_,1,-1,12); print("(cadre : l 2098 a 2345 est la place du seuil)"); passe("cadre clair","FUSELAGE",Z.CL,-1,-1,0); passe("cadre noir","FUSELAGE",Z.BN,-1,0,6)
V=[np.concatenate([G[g][0][i] for g in G for i in range(len(G[g][0]))])]; F=[]; k=0
for g in G:
    F.append(np.concatenate(G[g][1])+k); k+=G[g][2]
A=BVHTree.FromPolygons(V[0].tolist(),np.concatenate(F).tolist()); n=j=0; L=Counter()
LL=np.arange(0,Z.TOUR,3.)
for t in(-1.5,0,1.5):
    PP=Z.IN_(LL,t,0)
    for O in(np.array([10,14,-138.]),np.array([0,20,-120.]),np.array([5,0,-150.]),np.array([12,8,-125.])):
        for l,P in zip(LL,PP):
            d=P-O; d/=np.linalg.norm(d); n+=1
            if not tir(A,P-d*.05,d,60): j+=1; L[int(l//50*50)]+=1
print("porte fermee, joint de gorge ote : rayons",n,"jours",j,dict(L))

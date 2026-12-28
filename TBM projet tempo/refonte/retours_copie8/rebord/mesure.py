import sys, types; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
for n in ("bpy","mathutils","mathutils.bvhtree"): sys.modules.setdefault(n,types.ModuleType(n))
sys.modules["mathutils"].Matrix=sys.modules["mathutils"].Vector=object; sys.modules["mathutils.bvhtree"].BVHTree=object
import numpy as np, pieces6_porte as PO, peau as K; IN=25.4
PO.vitre_poignee(); c=K.C("vitre_porte6"); c0=K.C("vitre_porte"); v=K.verre("vitre_porte")
def fleche(P,nom):
    a,b=P[0],P[-1]; u=(b-a)/np.linalg.norm(b-a); d=(P-a)-((P-a)@u)[:,None]*u; print(nom,"longueur %.0f mm"%(np.linalg.norm(b-a)*IN),"fleche y,x (mm) :",[tuple(np.round(x[[1,0]]*IN,1)) for x in d[::max(1,len(d)//10)]])
L=np.arange(1180.,1741.,10.); q0=c0.a(L); P0=K.point(q0); print("arete commune  (a,y,x) po:",[tuple(np.round(p[[2,1,0]],2)) for p in P0[::7]]); fleche(P0,"arete commune")
k6=c.proche(q0)[0]; P6=K.point(c.a(k6)); fleche(P6,"arete garniture")
kv=v.proche(q0)[0]; Pv=K.exterieur(v.a(kv),0.0); fleche(Pv,"bord du verre, peau exterieure"); print("verre (a,y,x):",[tuple(np.round(p[[2,1,0]],2)) for p in Pv[::7]])
Pi=K.exterieur(v.a(kv),12.0); print("largeur appui",[round(float(np.linalg.norm(a-b)*IN),1) for a,b in zip(P0,Pi)][::7]); print("denivele appui y (mm)",[round(float((a-b)[1]*IN),1) for a,b in zip(Pi,P0)][::7]); print("avancee x (mm)",[round(float((a-b)[0]*IN),1) for a,b in zip(Pi,P0)][::7])
ce=[K.flanc(y,a,1)[0] for y,a in ((7.6,-140),(7.6,-120))]; print("ceinture y",[round(float(K._y_ceinture(np.array([a]))[0]),2) for a in (-144,-140,-135,-130,-125,-120,-116)])

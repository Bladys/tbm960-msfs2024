"""bl joint6.py [ancien] : jeu de porte vu a la normale de S, comme le controle independant (essai_montage/mesures.py) : rayons tires de 30 mm dans la cabine, tous les 5 mm le long du tour et 0,1 mm en travers, dans l'avion monte d'essai (apres.npz) ou mes pieces et celles de la porte sont remplacees par les .blend du jour.
`percee` : rayon qui ne touche rien. Puis les memes rayons penches de 20 et 40 degres en travers et en long. Ecrit travail_meca/joint6.json"""
import sys,json,numpy as np; sys.dont_write_bytecode=True
T="H:/TBM 980/TBM 960/TBM projet tempo/"; E=T+"refonte/porte6/essai_montage/"; O=T+"refonte/porte6/sortie/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]
import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector; import peau as K; from collections import Counter
A_=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
Q=np.load(E+"apres.npz"); P=Q["P"]/.0254; M=Q["M"]; meta=json.loads(str(Q["meta"]))
def lit(f):
    bpy.ops.wm.open_mainfile(filepath=f); R={}
    for o in bpy.data.objects:
        if o.type!="MESH" or not len(o.data.polygons): continue
        me=o.data; me.calc_loop_triangles(); c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3); W=np.array(o.matrix_world); c=c@W[:3,:3].T+W[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254; t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); R[o.name]=c[t.reshape(-1,3)]
    return R
if "ancien" not in A_:
    for f in ("mecanisme_essai.blend","pieces6_porte.blend"):
        N=lit(O+f); noms={m["noeud"] for m in meta if m["neuf"]}; ote=np.array([m["neuf"] and m["noeud"] in N for m in meta])[M]; print(f,"remplace",sum(n in noms for n in N),"ajoute",[n for n in N if n not in noms]); P,M=P[~ote],M[~ote]; L=[P]; I=[M]
        for n,X in N.items(): meta.append(dict(noeud=n,module="PORTES",mat="joint_noir" if "JOINT" in n else "x",cat=0,deux=False,neuf=True,g="")); L.append(X); I.append(np.full(len(X),len(meta)-1))
        P,M=np.concatenate(L),np.concatenate(I)
op=np.array([m["cat"]==0 for m in meta])[M]; c_=P.mean(1); op&=(c_[:,0]>8)&(c_[:,2]>-165)&(c_[:,2]<-95); P,M=P[op],M[op]; G=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); G/=np.linalg.norm(G,axis=1,keepdims=True)+1e-20; deux=np.array([m["deux"] for m in meta])[M]; A=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist())
def rayon(o,d,loin=8.):
    o=Vector(o); d=Vector(d).normalized(); r=0.
    for _ in range(40):
        h=A.ray_cast(o,d,loin)
        if h[0] is None: return None
        k=h[2]
        if deux[k] or G[k]@np.array(d)<0: return k,r+h[3]
        r+=h[3]+1e-4; o=h[0]+d*1e-4
c=K.C("porte_pilote"); ls=np.arange(0,c.longueur_mm,5.); ts=np.arange(-18,18.01,.1); R=[]
for l in ls:
    a=c.a(l); n=c.normale(l); q=np.concatenate([a+n*(t/25.4) for t in ts]); p=K.point(q); N=K.normale(q); pr=np.full(len(ts),999.); qu=[""]*len(ts)
    for i in range(len(ts)):
        h=rayon(p[i]+N[i]*30/25.4,-N[i])
        if h: pr[i]=h[1]*25.4-30; qu[i]=meta[M[h[0]]]["noeud"]
    i0=np.flatnonzero((pr>2)&(abs(ts)<=6)); w=0.
    if len(i0):
        i=j=i0[abs(ts[i0]).argmin()]
        while i>0 and pr[i-1]>2: i-=1
        while j<len(ts)-1 and pr[j+1]>2: j+=1
        w=(j-i+1)*.1
    v=np.flatnonzero(pr>900); prof90=int(((pr>90)&(pr<900)).sum()); jeu=(ts>-2)&(ts<2); R.append(dict(l=float(l),larg=round(w,1),au_dela_90mm=prof90,vide=[round(float(ts[k]),1) for k in v],fond=round(float(np.median(pr[jeu])),1),qui=Counter(np.array(qu)[jeu].tolist()).most_common(4)))
json.dump(R,open(T+"refonte/porte6/src/travail_meca/joint6"+("_ancien" if "ancien" in A_ else "")+".json","w"))
for nom,S in (("hors marchepied",[r for r in R if not 2140<=r["l"]<=2610]),("marchepied",[r for r in R if 2140<=r["l"]<=2610])):
    W=np.array([r["larg"] for r in S]); print(nom,"stations",len(S),"largeur med %.1f min %.1f max %.1f"%(np.median(W),W.min(),W.max()),"percees (rien touche)",sum(bool(r["vide"]) for r in S),"| stations ou un rayon touche a plus de 90 mm (compte percee par essai_montage/mesures.py)",sum(r["au_dela_90mm"]>0 for r in S))
    for r in S:
        if r["vide"]: print("   l %5.0f larg %4.1f : %3d vides, t %5.1f a %5.1f | "%(r["l"],r["larg"],len(r["vide"]),r["vide"][0],r["vide"][-1]),r["qui"])
# rayons penches
a=c.a(ls); n=c.normale(ls); B=Counter(); nb=0; ou=Counter()
for t in np.arange(-2,2.01,.25):
    q=a+n*(t/25.4); p=K.point(q); N=K.normale(q); X=K.point(q+n*.05)-p; X/=np.linalg.norm(X,axis=1)[:,None]; Y=np.cross(N,X)
    for bx in (-.84,-.36,0,.36,.84):
        for by in (-.84,-.36,0,.36,.84):
            D=-(N+X*bx+Y*by)
            for i in range(len(ls)):
                nb+=1
                if rayon(p[i]-D[i]*.02,D[i]) is None: B[(bx,by)]+=1; ou[int(ls[i]//50*50)]+=1
print("rayons penches partis du jeu :",nb,"sortent",sum(B.values()),dict(B)); print("   par l :",sorted(ou.items()))

# des dix tetes de jours.py : rayons vers le jeu, et vers toute l'echancrure du marchepied
TETES=dict(pilote=(.32,.566,-3.62),pilote_haut=(.05,.80,-3.70),pilote_avant=(.25,.55,-3.05),pilote_droit=(.10,.60,-3.35),copilote=(-.32,.566,-3.62),derriere_pilote=(.25,.70,-4.05),photo21=(.25,.78,-3.60),allee_av=(0,.60,-4.60),passager_g=(.33,.35,-5.30),passager_d=(-.33,.35,-5.30)); L3=np.arange(0,c.longueur_mm,3.)
for nom,o in TETES.items():
    o=np.array(o)/.0254; o=np.array([o[0],o[1],o[2]]); nb=0; so=Counter()
    for t in list(np.arange(-2.,2.01,.4))+list(np.arange(-16,34,2.)):
        L=L3 if abs(t)<=2 else L3[(L3>2140)&(L3<2610)]; q=c.a(L)+c.normale(L)*(t/25.4); p=K.point(q); N=K.normale(q)
        for i in range(len(L)):
            d=p[i]-o; d/=np.linalg.norm(d)
            if d@N[i]>-.05: continue
            nb+=1
            if rayon(p[i]-d*.4,d,40.) is None: so[int(L[i]//50*50)]+=1
    print("tete %-16s rayons %5d sortent %d"%(nom,nb,sum(so.values())),dict(so))

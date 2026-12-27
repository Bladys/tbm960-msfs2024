import pickle as _p; ANN,FON,SURF=_p.load(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v4/c2/ids.pkl","rb"))
import sys; exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v4/c2/scene.py").read())
from mathutils.bvhtree import BVHTree
tp=pickle.load(open(D+"topo.pkl","rb")); C=tp["C"]; rep=pickle.load(open(D+"rep.pkl","rb")); c0,ax,Mc,Wg,no=(np.array(rep[k]) for k in ("c0","ax","Mc","Wg","no"))
oV,oT=pickle.load(open(D+"ord.pkl","rb"))
o=bpy.data.objects["PP_GARNITURE_HAUT"]; me=o.data; me.calc_loop_triangles()
n=lambda v: v/np.linalg.norm(v)
H=lambda p: B(np.array(p,float)*.0254); I=.0254
oeil=np.array([.32,.566,-3.62])/I
q,e=K.vers_carte(c0[None]); o0=c0-K.normale(q)[0]*e[0]/25.4
def bvh(t,avec):
    A=porte(t); autres=[]
    for ob in [x for x in s.objects if x.type=="MESH" and x.name!="PP_GARNITURE_HAUT" and not x.name.startswith("dec_glace") and "ETIQUETTE" not in x.name]:
        W=ob.matrix_world; autres.append(BVHTree.FromPolygons([W@v.co for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons]))
    W=o.matrix_world
    tri=[tuple(x.vertices) for i,x in enumerate(me.loop_triangles) if avec or C[i] not in (SURF,ANN,FON)]
    g=[BVHTree.FromPolygons([W@v.co for v in me.vertices],tri)]
    if not avec: g.append(BVHTree.FromPolygons([A@H(p) for p in oV],[tuple(x) for x in oT]))
    return A,g,autres
def est_g(g,autres,E,d):
    a=min((h[3] for h in (b.ray_cast(E,d) for b in g) if h[0] is not None),default=1e9)
    if a>1e8: return False
    b=min((h[3] for h in (x.ray_cast(E,d) for x in autres) if h[0] is not None),default=1e9)
    return a<=b+1e-6
def mesure(nom,t,E_H,lie):
    out={}
    for avec in (True,False):
        A,g,autres=bvh(t,avec)
        E=A@H(E_H) if lie else H(E_H)
        L=[]
        for smm in range(-110,151,10):
            P=A@H(o0+ax*smm/25.4); P2=A@H(o0+ax*(smm+5)/25.4)
            F=(P-E); dist=F.length; F.normalize()
            u=(P2-P); u-=F*u.dot(F); u.normalize()
            vers=(A.to_3x3()@B(Wg)); p=F.cross(u); p.normalize()
            if p.dot(vers)<0: p=-p
            # parcours perpendiculaire au montant, dans le plan image (mm a la distance du montant)
            xs=np.arange(-160,80,.5)/1000
            hit=[est_g(g,autres,E,((P+p*float(x))-E).normalized()) for x in xs]
            # plage de garniture contenant le point situe 8 mm en retrait du bord de S, sinon la plus proche
            idx=[i for i,h in enumerate(hit) if h]
            if not idx: L.append(None); continue
            runs=[]; a=idx[0]; b=a
            for i in idx[1:]:
                if i==b+1: b=i
                else: runs.append((a,b)); a=b=i
            runs.append((a,b))
            k0=int(np.argmin(abs(xs-(-.010))))
            r=min(runs,key=lambda r: 0 if r[0]<=k0<=r[1] else min(abs(r[0]-k0),abs(r[1]-k0)))
            L.append((xs[r[0]]*1000,xs[r[1]]*1000,dist))
        out[avec]=L
    print("==",nom)
    best=(0,0,0)
    lig=[]
    for k,smm in enumerate(range(-110,151,10)):
        a,b=out[True][k],out[False][k]
        if a is None or b is None: continue
        deb=a[1]-b[1]; larg=a[1]-a[0]
        lig.append("s%d:%.1f/%.0f"%(smm,deb,larg))
        if deb>best[0]: best=(deb,100*deb/larg,smm)
    print("   debord (mm vus)/largeur vue du montant :"," ".join(lig))
    print("   MAX debord %.1f mm vus = %.0f %% de la largeur vue (s=%d) ; distance %.2f m"%(best[0],best[1],best[2],out[True][12][2] if out[True][12] else 0))
for t in (0,.55,1.0):
    mesure("oeil pilote, porte %.2f"%t,t,oeil,False)
pass #mesure("oeil pilote -10cm bas, porte fermee",0,oeil+np.array([0,-.1,0])/I,False)
pass #mesure("oeil pilote +8cm vers l'interieur, porte fermee",0,oeil+np.array([-.08,0,0])/I,False)
pass #mesure("de face cabine 0,6 m (perpendiculaire), porte fermee",0,c0+Mc*.6/I,False)
pass #mesure("cadrage photo porte ouverte (lie a la porte)",1.0,c0+n(n(Mc)*.85+np.array([0,-.35,0])-n(np.array([0,0,1]))*.15)*.75/I,True)
pass #mesure("cabine angle 30 deg vers glace (lie a la porte)",1.0,c0+n(n(Mc)*.85+n(Wg)*.5)*.75/I,True)
import math
e1=n(Mc-(Mc@ax)*ax); e2=n(Wg-(Wg@ax)*ax-(Wg@e1)*e1)
def dire(th,el): t,p=math.radians(th),math.radians(el); return (e1*math.cos(t)+e2*math.sin(t))*math.cos(p)+ax*math.sin(p)
for th in (-30,-15):
    for el in (-40,0):
        mesure("lie a la porte, angle %d (cote tranche), elevation %d, 0,75 m"%(th,el),1.0,c0+dire(th,el)*.75/I,True)
Ew=mat_porte(1.0)@H(c0); E=H(oeil); d=mat_porte(1.0).to_3x3().inverted()@(E-Ew); d=np.array([d.x,-d.z*0+d.z,d.y])
d=mat_porte(1.0).to_3x3().inverted()@(E-Ew); dh=n(np.array([d.x,d.z,-d.y])); print("siege porte 100 %%, vu depuis la porte : angle section %.0f, elevation %.0f"%(math.degrees(math.atan2(dh@e2,dh@e1)),math.degrees(math.asin(dh@ax))))

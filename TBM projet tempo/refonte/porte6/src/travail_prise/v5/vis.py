# bl vis.py "<liste de reglages>" : part du creux visible (surface vraie, 1200 points) selon l'angle, sans construire la porte
import sys,math,time; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np, peau as K, pieces6_prise as PR
from mathutils.bvhtree import BVHTree; from mathutils import Vector
IN=25.4; EYE=np.array([.32,.566,-3.62])/.0254; u=lambda v: v/np.linalg.norm(v)
for k in eval(sys.argv[sys.argv.index("--")+1]):
    for a,b in k.items(): assert hasattr(PR,a),a; setattr(PR,a,b)
    PR.FONDU=(PR.XB+PR.BAS[0]-2,0,0,PR.XB+PR.HAUT_[1]+2); PR.R0=PR.LARG/2+PR.R_BORD/2; o=PR._M.get("ord"); PR._M.clear(); 
    if o: PR._M["ord"]=o
    try:
        m=PR.ebrasement(); cr=PR.creux(); W=cr[2]+cr[3]; bv=BVHTree.FromPolygons(m.V.tolist(),m.triangles().tolist()); t=W.triangles(); X=W.V[t]; ar=np.linalg.norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]),axis=1); r=np.random.default_rng(3); i=r.choice(len(t),1200,p=ar/ar.sum()); a,b=r.random((2,1200)); g=a+b>1; a[g],b[g]=1-a[g],1-b[g]; P=X[i,0]+(X[i,1]-X[i,0])*a[:,None]+(X[i,2]-X[i,0])*b[:,None]
        def vu(E):
            n=0
            for p in P: d=p-E; l=np.linalg.norm(d); h=bv.ray_cast(Vector(E),Vector(d/l),l+.01); n+=h[0] is None or h[3]>=l-.0157
            return round(n/12.,1)
        rim=PR.surface(*cr[0]); c0=rim.mean(0); q,_=K.vers_carte(c0[None]); M=K.normale(q)[0]; ax=np.linalg.svd(rim-c0)[2][0]; ax*=np.sign(ax[1]); va=.5*np.cross(rim,np.roll(rim,-1,0)).sum(0); va*=np.sign(-va@(cr[3].V.mean(0)-c0)); ve=PR._repere(PR._lit(np.array([PR.XC])))[1][0]; e1=u(M-(M@ax)*ax); e2=u(ve-(ve@ax)*ax-(ve@e1)*e1)
        D=lambda th,el: c0+((e1*math.cos(math.radians(th))+e2*math.sin(math.radians(th)))*math.cos(math.radians(el))+ax*math.sin(math.radians(el)))*700/IN
        H,Cc=PR.coupe()["nu"],PR.coupe()["C"]; s=np.sqrt(((Cc[:,None]-H[None,::8])**2).sum(2)).min(1).max(); e,vv=PR.mesures()["volume plein cm3"] if 0 else 0,0
        xz=PR._colonnes(PR.FONDU[0]-26,PR.FONDU[3]+26); am=[]
        for v_ in PR._rangs()[0][4:-3]: p=PR.surface(xz,np.full(len(xz),v_)); d=K._unit(np.diff(p,axis=0)); am.append(np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1))).max())
        print("colonnes",len(xz),"angle %.1f"%max(am)); print("==",k,"| ouverture %.1f saillie %.2f L %s fin %.0f tri %d"%(math.degrees(math.acos(u(va)@M)),s,[round(float(x),1) for x in PR.coupe()["L"]],math.degrees(PR.coupe()["p"][2]),len(m.triangles())))
        print("   ",{"%d/%d"%(th,el):vu(D(th,el)) for th,el in ((20,-60),(26,0),(30,-60),(30,0),(30,60),(35,0),(40,0),(45,0))},dict(pil=vu(EYE),g8=vu(EYE+np.array([.08,0,0])/.0254),ar15=vu(EYE+np.array([0,0,-.15])/.0254),bas10=vu(EYE+np.array([0,-.1,0])/.0254),basar=vu(c0+u(M+np.array([0,-.5,-.8]))*.6/.0254),rang2=vu(EYE+np.array([0,0,-1.])/.0254)),flush=True)
    except Exception as x: print("==",k,"ECHEC",repr(x)[:200])

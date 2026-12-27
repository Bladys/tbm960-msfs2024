# $PY run.py vu.py "[dict(...),...]" : part du creux vue (pixels d'identite, sans Blender) depuis plusieurs yeux ; volume, saillie
import sys,os,math; import numpy as np, pieces6_prise as PR, peau as K
C3="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_3/"; os.chdir(C3); s=open("ras.py",encoding="utf-8").read().replace('R=pickle.load(open("porte.pkl","rb")); M=pickle.load(open("meca.pkl","rb"))','R={}; M={}'); exec(s); c,ea,eb,n=np.load("axes.npy"); IN=25.4
def obj(m,nom): t=m.triangles(); return dict(nom=nom,v=m.V,t=t,n=m.N[t],col=np.tile((.8,.75,.67),(len(t),1)),uv=None,tex=False)
U=lambda v: v/np.linalg.norm(v); P,W,Mn=(z[0] for z in PR._repere(PR._lit(np.array([PR.XC])))); ax=U(ea*np.sign(ea[1])); e1=U(Mn-(Mn@ax)*ax); e2=U(W-(W@ax)*ax-(W@e1)*e1)
D=lambda th: c+(e1*math.cos(math.radians(th))+e2*math.sin(math.radians(th)))*700/IN
Y=dict(pilote=OEIL,gauche8=OEIL+np.array([.08,0,0])/.0254,arr15=OEIL+np.array([0,0,-.15])/.0254,bas10=OEIL+np.array([0,-.1,0])/.0254,haut8=OEIL+np.array([0,.08,0])/.0254,a30=D(30),a35=D(35),a40=D(40))
base={k:getattr(PR,k) for k in dir(PR) if k.isupper() or k in("NAPPE","HAUT_","QUEUE")}
for r in eval(sys.argv[1]):
    for a,b in base.items(): setattr(PR,a,b)
    for a,b in r.items(): assert hasattr(PR,a),a; setattr(PR,a,b)
    F=[PR.XB+PR.BAS[0]-2,0,0,PR.XB+PR.HAUT_[1]+2]
    for k in (0,1):
        if PR.NAPPE[k]: F[3*k]=PR.XC+PR.NAPPE[k][0]+(8 if k else -8)
    PR.FONDU=tuple(F); PR.R0=PR.LARG/2+PR.R_BORD/2; o=PR._M.get("ord"); PR._M.clear(); PR._M.update(ord=o) if o else 0
    try:
        m=PR.ebrasement(); cr=PR.creux(); L=[obj(m,"e"),obj(cr[2]+cr[3],"c")]; q={}          # m contient aussi le creux : la difference d'image se lit sur le creux seul pose dessus
        for k,E in Y.items(): _,i1,z1=rend([L[0]],E,c,f=4.5*np.linalg.norm(E-c)*IN/600,taille=(520,420),ids=True,ss=2); _,i2,z2=rend([L[1]],E,c,f=4.5*np.linalg.norm(E-c)*IN/600,taille=(520,420),ids=True,ss=2); g=i2>=0; q[k]=round(100*float((g&(z2<=z1+.004)).sum()/max(g.sum(),1)),1)
        X=np.arange(PR.FONDU[0],PR.FONDU[3],1.); e=PR._saillie(X); vol,_=PR.volume(PR.surface,np.linspace(PR.FONDU[0],PR.FONDU[3],95),np.linspace(0,4,241)); print("==",r,"\n   volume %.1f saillie %.2f mi-h %d |"%(vol,e.max(),(e>.5*e.max()).sum()),q,"tri",len(m.triangles()),flush=True)
    except Exception as x: print("==",r,"ECHEC",repr(x)[:150],flush=True)

# calage commun des cameras et des points du train avant ; repere de la jambe : X vers la gauche de l'avion, Y vers le haut le long de la jambe, Z vers l'avant ; pouces
import sys, math, json, numpy as np
sys.path.insert(0,sys.argv[1]); from points import OBS,FUT,PHARE,RAIN,BORD
Q=json.load(open(sys.argv[1]+'/contours.json')); JANTE={k:[p[1:] for p in Q['jante'+k]] for k in('1087','1088')}; CB=json.load(open(sys.argv[1]+'/courbes1096.json')); PNEU={k:[p[1:] for p in Q['pneu'+k]] for k in('1087','1088')}
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
R_JANTE=float(sys.argv[2]) if len(sys.argv)>2 else 3.3
F0=2948.; FR=list(OBS); C0=np.array([1920.,1080.])
# parametres : cameras (rotvec, t) ; f commun aux vues 108x/109x/1069 et f des vues de face ; points
P0=dict(UL=(1.6,0,2.2),TR=(1.6,-.9,2.4),LL=(1.6,-4.6,2.4),AP=(1.0,-1.0,.0,6.0,.0,6.0),RP=(1.4,3.0),RM=(1.6,1.4,2.8),BR=(1.9,1.4,2.2),VSd=(-.5,3.5,3.0),VSg=(1.2,2.9,3.0),BO=(-4.6,3.0),CL=(3.6,-15,.9),AX=(4.2,-15.4,0),PA=(1.0,3.0,-3.0),GA=(1.8,-.6,-5.2),xj=(1.9,),RT=(7.05,),PH=(1.0,2.6,3.6,2.2,-.2),RG=(.75,),RD=(2.45,))
noms=list(P0); taille=[len(P0[n]) for n in noms]
def init_cam(k):
    # direction de la camera (depuis la jambe) : gauche et haut, trois quarts, ou devant
    if k in("1086.5","1087","1088"): az,el,D=math.radians(90),math.radians(28),73
    elif k in("1096","1069"): az,el,D=math.radians(32),math.radians(18),70 if k=="1096" else 95
    else: az,el,D=math.radians(0),math.radians(12),230 if k=="509" else 170
    dirc=np.array([math.sin(az)*math.cos(el),math.sin(el),math.cos(az)*math.cos(el)]); 
    cible=np.array([0,-6,0]); pos=cible+dirc*D
    zc=(cible-pos)/D; xc=np.cross(zc,[0,1,0]); xc/=np.linalg.norm(xc); yc=np.cross(zc,xc)   # x droite, y bas, z avant
    M=np.array([xc,yc,zc]); u=np.mean([p for p in OBS[k].values()],0); 
    # decale la cible sur le milieu des points observes
    d=(np.array(u)-C0)/F0; M2=Rot.from_rotvec([d[1],-d[0],0]).inv().as_matrix()@M
    return np.r_[Rot.from_matrix(M2).as_rotvec(),-M2@pos]
def deplie(v):
    cams={k:v[6*i:6*i+6] for i,k in enumerate(FR)}; j=6*len(FR); f1,f2,delta=v[j:j+3]; j+=3; P={}
    for n,s in zip(noms,taille): P[n]=v[j:j+s]; j+=s
    return cams,f1,f2,delta,P
def pts(P,delta):
    cd,sd=math.cos(delta),math.sin(delta); fixe=lambda p: np.array([cd*p[0]+sd*p[2],p[1],-sd*p[0]+cd*p[2]])
    q=dict(ULg=P["UL"],TRg=P["TR"],LLg=P["LL"],APg=(P["AP"][0],P["AP"][2],P["AP"][3]),APd=(P["AP"][1],P["AP"][4],P["AP"][5]),RPc=(0,P["RP"][0],P["RP"][1]),BOc=(0,P["BO"][0],P["BO"][1]),CLa=P["CL"],AXg=P["AX"])
    q={k:np.array(x,float) for k,x in q.items()}
    q["RMg"]=fixe(P["RM"]); q["RMd"]=fixe((-P["RM"][0],P["RM"][1],P["RM"][2])); q["BRg"]=fixe(P["BR"]); q["BRd"]=fixe((-P["BR"][0],P["BR"][1],P["BR"][2]))
    q["VSd"]=fixe(P["VSd"]); q["VSg"]=fixe(P["VSg"]); q["PAg"]=fixe(P["PA"]); q["GAg"]=fixe(P["GA"]); return q
def proj(cam,f,X):
    Y=Rot.from_rotvec(cam[:3]).apply(np.atleast_2d(X))+cam[3:]; return Y[:,:2]/Y[:,2:]*f+C0
TH=np.linspace(0,2*np.pi,181)
def res(v,detail=False):
    cams,f1,f2,delta,P=deplie(v); q=pts(P,delta); r=[]; D={}
    for k in FR:
        f=f2 if k in("509","510") else f1; sig=1.0 if k in("509","510") else 1.5
        for n,u in OBS[k].items():
            e=(proj(cams[k],f,q[n])[0]-np.array(u))/sig; r+=list(e); D[(k,n)]=e*sig
        if k in FUT:
            L=proj(cams[k],f,[[0,-1.5,0],[0,-4.5,0]]); dl=L[1]-L[0]; nn=np.array([-dl[1],dl[0]])/np.linalg.norm(dl)
            for g,dr in FUT[k]:
                m=(np.array(g)+np.array(dr))/2; e=float((m-L[0])@nn); r.append(e/1.5); D[(k,"fut")]=np.array([e,0])
        if k in JANTE:
            c=np.c_[np.full_like(TH,P["xj"][0]),P["AX"][1]+R_JANTE*np.cos(TH),P["AX"][2]+R_JANTE*np.sin(TH)]; E=proj(cams[k],f,c)
            for u in JANTE[k]:
                w=E-np.array(u); d2=(w**2).sum(1); i=int(d2.argmin()); a=E[i-1]; b=E[(i+1)%180]; tg=(b-a)/np.linalg.norm(b-a); e=float((np.array(u)-E[i])@np.array([-tg[1],tg[0]])); r.append(e/3); D.setdefault((k,"jante"),[]).append(round(e,1))
        if k in PNEU:
            # silhouette : enveloppe des cercles du profil (x, r) du pneu ; roue centree en X=0
            RT=P["RT"][0]; prof=[(-2.0,-.55),(-1.6,-.18),(-1.0,-.03),(0,0),(1.0,-.03),(1.6,-.18),(2.0,-.55),(2.3,-1.1)]
            cen=proj(cams[k],f,[0,P["AX"][1],P["AX"][2]])[0]; U=np.array(PNEU[k])-cen; au=np.arctan2(U[:,1],U[:,0]); ru=np.hypot(*U.T); best=np.zeros(len(U))
            for x,dr in prof:
                c=np.c_[np.full_like(TH,x),P["AX"][1]+(RT+dr)*np.cos(TH),P["AX"][2]+(RT+dr)*np.sin(TH)]; W=proj(cams[k],f,c)-cen; aw=np.arctan2(W[:,1],W[:,0]); rw=np.hypot(*W.T); o=np.argsort(aw); best=np.maximum(best,np.interp(au,aw[o],rw[o],period=2*np.pi))
            e=ru-best; r+=list(e/4); D[(k,"pneu")]=[round(float(z),1) for z in e]
        if k=="1096":
            for nom,X,R in(("jante",P["xj"][0],R_JANTE),("rain1",-P["RG"][0],P["RT"][0]-.12),("rain2",P["RG"][0],P["RT"][0]-.12)):
                E=proj(cams[k],f,np.c_[np.full_like(TH,X),P["AX"][1]+R*np.cos(TH),P["AX"][2]+R*np.sin(TH)])
                for u in CB[nom]:
                    w=E-np.array(u); i=int((w**2).sum(1).argmin()); a=E[i-1]; b=E[(i+1)%180]; tg=(b-a)/np.linalg.norm(b-a); e=float((np.array(u)-E[i])@np.array([-tg[1],tg[0]])); r.append(e/3); D.setdefault((k,nom),[]).append(round(e,1))
        if k in PHARE:
            xl,yl,zl,rl,ti=P["PH"]; loc=np.c_[rl*np.cos(TH),rl*np.sin(TH)*math.cos(ti),rl*np.sin(TH)*math.sin(ti)]+[xl,yl,zl]
            cd_,sd_=math.cos(delta),math.sin(delta); loc=np.c_[cd_*loc[:,0]+sd_*loc[:,2],loc[:,1],-sd_*loc[:,0]+cd_*loc[:,2]]; E=proj(cams[k],f,loc)
            for u in PHARE[k]:
                w=E-np.array(u); i=int((w**2).sum(1).argmin()); a=E[i-1]; b=E[(i+1)%180]; tg=(b-a)/np.linalg.norm(b-a); e=float((np.array(u)-E[i])@np.array([-tg[1],tg[0]])); r.append(e/2); D.setdefault((k,"phare"),[]).append(round(e,1))
        if k in RAIN:
            for paire,X,R in [(q,P["RG"][0],P["RT"][0]-.15) for q in RAIN[k]]+[(q,P["RD"][0],P["RT"][0]-2.2) for q in BORD[k]]:
                for u,sg in zip(paire,(-1,1)):
                    demi=np.sin(TH)>=0 if X<2 else np.ones_like(TH,bool); c=np.c_[np.full_like(TH,sg*X),P["AX"][1]+R*np.cos(TH),P["AX"][2]+R*np.sin(TH)][demi]; E=proj(cams[k],f,c); pr=np.abs(E[:,1]-u[1])<3; x_=(E[pr,0] if pr.any() else E[np.abs(E[:,1]-u[1]).argmin()][None,0]); e=float(u[0]-(x_.max() if sg>0 else x_.min())); r.append(e/1.5); D.setdefault((k,"rain"),[]).append(round(e,1))
    r+=[(f1-F0)/15,(f2-F0)/60,delta/math.radians(2)]
    return D if detail else np.array(r)
v0=np.r_[np.concatenate([init_cam(k) for k in FR]),F0,F0,0,np.concatenate([np.array(P0[n],float) for n in noms])]
best=None
for loss in("soft_l1",):
    s=least_squares(res,v0,loss=loss,x_scale="jac",max_nfev=600); s=least_squares(res,s.x,loss=loss,x_scale="jac",max_nfev=600)
cams,f1,f2,delta,P=deplie(s.x); D=res(s.x,True)
print("cout",round(s.cost,2),"f",round(f1),round(f2),"braquage deg",round(math.degrees(delta),2))
for n in noms: print("%-4s"%n,np.round(P[n],2))
for k in FR: print(k,"cam a",np.round(-Rot.from_rotvec(cams[k][:3]).inv().apply(cams[k][3:]),1)," ecarts:",{n:tuple(float(q) for q in np.round(e,1)) for (kk,n),e in D.items() if kk==k and n not in("jante","pneu","phare","rain","rain1","rain2")}); [print("     ",z,"moy %.2f ecart-type %.2f"%(np.mean(D[(k,z)]),np.std(D[(k,z)]))) for z in("jante","pneu","phare","rain","rain1","rain2") if (k,z) in D]
json.dump(dict(v=[float(z) for z in s.x],R=R_JANTE),open(sys.argv[1]+"/faisceau.json","w"))

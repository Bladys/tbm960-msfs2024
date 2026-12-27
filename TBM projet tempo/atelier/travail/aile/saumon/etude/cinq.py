# deux cameras : N2PD (gros plan) et F-HAHF EB237651 (6 m, cote avant gauche) ; memes blocs, meme fenetre ; photo aerienne en appoint
import sys, io, contextlib
src=open(sys.argv[2]+"/jointb.py",encoding="utf-8").read(); src=src[:src.index('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
WH=(3840,2560); a_=lambda L,k,o: np.array(L,float)/k+np.array(o,float); LA=lambda L: a_(L,5.6,(2280,1160)); WL=lambda L: a_(L,3.6,(2800,880))
H=dict(boudin=LA([(300,265),(225,310),(150,375),(85,450),(55,510),(62,555),(100,590),(150,612),(195,625)]),
 ji=LA([(445,245),(380,285),(330,315),(280,355),(230,405),(200,445),(187,490),(195,535),(230,570),(280,600)]),
 fen=LA([(218,495),(225,455),(250,410),(300,360),(350,315),(420,275),(500,255),(600,245),(700,240),(800,230),(870,215),(930,200),(1000,190),(1080,190),(1160,205),(1240,235),(1300,270),(1340,310),(1357,345),(1350,385),(1325,425),(1280,465),(1220,510),(1160,550),(1100,580),(1040,592),(960,592),(880,588),(800,585),(700,588),(600,590),(500,595),(400,600),(330,592),(280,575),(245,545)]),
 je=LA([(1375,150),(1430,170),(1480,200),(1515,245),(1535,300),(1535,345),(1520,395),(1490,445),(1440,505),(1380,560),(1330,595)]),
 vis=LA([(1375,185),(1367,530),(172,365)]),
 arc=LA([(725,285),(690,325),(668,370),(660,415),(662,450),(675,490),(700,520),(735,545)]),
 ba=WL([(0,995),(60,950),(100,915),(230,800),(360,685),(540,525),(720,362),(900,200)]),coin=WL([(970,135)]),haut=WL([(1000,125),(1080,120),(1180,122),(1300,137)]),
 bf=WL([(1412,158),(1370,250),(1260,470),(1180,640),(1100,780),(1030,915),(990,995),(900,1150),(840,1230),(780,1290),(720,1335),(650,1380),(580,1410)]),bas=WL([(400,1420),(200,1432),(0,1440)]))
# diodes allumees du feu : dessus (3 rangs, 4 colonnes), carte inclinee (3, 4, 5), vis du socle
Lf,If=[],[]
hp=EP+.055
for z,r in ((.324,((1140,355),(1170,355),(1198,355),(1227,356))),(0,((1141,385),(1170,385),(1198,385),(1227,386))),(-.324,((1142,414),(1171,414),(1199,415),(1228,415)))): Lf+=[(x,z,1.86+hp) for x in (1.90,2.25,2.60,2.95)]; If+=r
Lf+=[inc_(1.485,z,hp) for z in (.324,0,-.324)]; If+=[(1089,355),(1090,385),(1091,414)]
Lf+=[inc_(1.11,z,hp) for z in (.486,.162,-.162,-.486)]; If+=[(1064,343),(1065,373),(1066,402),(1065,431)]
Lf+=[inc_(.735,z,hp) for z in (.648,.324,0,-.324,-.648)]; If+=[(1041,330),(1042,360),(1043,389),(1044,418),(1043,447)]
Lf+=[(.638,.485,.43),(.638,-.485,.43)]; If+=[(969,350),(969,435)]; Lf=np.array(Lf); If=LA(If)
# phare : bord gauche du cadre (x) et coin bas droit
PHG=LA([(560,345),(561,450),(562,555)]); PHC=LA([(738,545)])
J=json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/photos_fus.json"))["cameras"]["fhahf651"]; RH=np.array(J["R"]); 
# convention du fuselage : essayer les signes pour retrouver la mienne (x droite, y bas, z devant)
ref=np.array([[241,4,-138.],[266,30,-185]]); best_=None
for s in ((1,1,1),(1,-1,-1),(1,1,-1),(1,-1,1)):
    for tr in (0,1):
        R_=(RH.T if tr else RH)*np.array(s)[:,None]
        if np.linalg.det(R_)<0: continue
        z=(ref-np.array(J["pos"]))@R_.T
        if (z[:,2]>0).all():
            u=WH[0]/2+J["f"]*z[:,0]/z[:,2]; v=WH[1]/2+J["f"]*z[:,1]/z[:,2]; e=abs(u[0]-2420)+abs(v[0]-1230)
            if best_ is None or e<best_[0]: best_=(e,s,tr,u,v,R_)
print("camera fuselage",best_[:5]); cH0=np.r_[Ro.from_matrix(best_[5]).as_rotvec(),np.array(J["pos"]),math.log(J["f"])]
QS_=float(S.Q_SOMMET); tg=np.linspace(-1,1,81); qg=np.r_[np.arange(228,250,1.0),np.arange(250,QS_,1.0),QS_]; exec(open(sys.argv[2]+"/surf.py",encoding="utf-8").read()) if "brut" not in globals() else None
GT=brut(qg[:,None],tg[None]); BF=brut(np.linspace(240.2,QS_,90),1.0); fs=np.linspace(0,1,40); QSf=QS_-.55*fs**2.2-np.where(fs*9.7<1.05,1.05-np.sqrt(np.maximum(1.05**2-(1.05-np.minimum(fs*9.7,1.05))**2,0)),0); 
su_,sl_=S._long(QSf); TOP=(pt(QSf,-fs*su_)+pt(QSf,fs*sl_))/2
def envH(c,X,s):
    I=proj(c,GT.reshape(-1,3),WH).reshape(GT.shape[:2]+(2,)); Y=[]
    for j in range(I.shape[1]): x,y=I[:,j,0],I[:,j,1]; o=np.argsort(x); Y.append(np.interp(X,x[o],y[o],left=np.nan,right=np.nan))
    Y=np.array(Y); return np.nanmin(Y,0) if s<0 else np.nanmax(Y,0)
def leverW(c,px,W): 
    global WN
    w=WN; WN=W
    try: return lever(c,px)
    finally: WN=w
def dis(P,Q,ferme=False): return dcourbe(P,Q,ferme)
def resH(cH,P,N,W_):
    r={}; r["H boudin"]=dis(H["boudin"],proj(cH,B3,WH))/1.2; r["H bf"]=dis(H["bf"],proj(cH,BF,WH))/2.0; r["H haut"]=dis(H["haut"],proj(cH,TOP,WH))/2.0; r["H ba"]=(envH(cH,H["ba"][:,0],-1)-H["ba"][:,1])/2.5; r["H bas"]=(envH(cH,H["bas"][:,0],1)-H["bas"][:,1])/3
    Rp=Rphare(*P[3:]); Rn=Rn_(N[3:]); r["H feu"]=(proj(cH,Lf@Rn.T+N[:3],WH)-If).ravel()/.8
    g=proj(cH,np.array([[-L,H_,0] for H_ in (H_PH,0,-H_PH)])@Rp.T+P[:3],WH); r["H phare g"]=(g[:,0]-PHG[:,0])/1.0; k=proj(cH,np.array([[L,-H_PH,0]])@Rp.T+P[:3],WH); r["H phare c"]=(k-PHC).ravel()/1.5; r["H f"]=np.array([(cH[6]-cH0[6])/.03]); return r
H_PH=82.5*MM/2
def res2(p,det=False):
    c,P,N,cH=p[:7],p[7:13],p[13:19],p[19:26]; r={}
    r["N boudin"]=dcourbe(boud,proj(c,B3,WN))/4; h,b=env(c); r["N haut"]=h/6; r["N bas"]=b/12
    Rp=Rphare(*P[3:]); r["N phare"]=(proj(c,VPH@Rp.T+P[:3],WN)-IPH).ravel()/1.5; r["phare_ang"]=np.array([(P[3]-0)/rad(3),(P[4]+rad(2.5))/rad(2),(P[5]-rad(6.5))/rad(1.5)])
    Rn=Rn_(N[3:]); r["N feu"]=(proj(c,LN@Rn.T+N[:3],WN)-IN).ravel()/3; r["feu_ang"]=N[3:]/rad(2.0)
    r.update(resH(cH,P,N,None))
    q,v=lever(c,FEp); X=S3(q,v); r["N>A fen"]=dcourbe(AIR["fenetre"],fA(X),True)/1.5; r["N>H fen"]=dis(H["fen"],proj(cH,X,WH),True)/1.5
    q2,v2=lever(c,JEp); r["N>H je"]=dis(H["je"],proj(cH,S3(q2,v2),WH))/2; q3,v3=lever(c,JIp); r["N>H ji"]=dis(H["ji"],proj(cH,S3(q3,v3),WH))/2
    b_=fA(np.array([[-L,0,0],[L,0,0]])@Rp.T+P[:3])[:,0]; r["A phare"]=(b_-np.array([2255.3,2281.7]))/2.0; r["marge"]=np.maximum(prof(coins@Rp.T+P[:3])+.06,0)/.05; r["focale"]=np.array([(c[6]-math.log(2900))/1.0])
    if det:
        for k,a in r.items(): print("  %-10s"%k,np.round(a,1).tolist()[:46])
    return np.concatenate([np.nan_to_num(np.ravel(a),nan=20.0) for a in r.values()])

# hauteur apparente des diodes au-dessus des cartes : inconnue commune
DN=np.zeros((len(LN),3)); DH=np.zeros((len(Lf),3)); nin=np.array([-math.sin(TH),0,math.cos(TH)]); DN[:17]=nin; DN[17:35]=[0,0,1.]; DH[:12]=[0,0,1.]; DH[12:24]=nin
LN0,Lf0=LN.copy(),Lf.copy()
def res3(p,det=False):
    global LN,Lf
    LN=LN0+DN*p[26]; Lf=Lf0+DH*p[26]; return np.r_[res2(p[:26],det),p[26]/.1]
XS=np.r_[.01,.01,.01,1,1,1,.05,1,1,1,.05,.05,.05,1,1,1,.05,.05,.05,.01,.01,.01,3,3,3,.03,.03]

arcN=np.array([(995,535),(975,558),(955,590),(944,622),(940,650),(941,675),(945,700),(953,725),(965,745),(988,770),(1018,793)],float)
def arc3(cc,W,arc,N):
    nz=Rn_(N[3:])[:,2]; R=Ro.from_rotvec(cc[:3]).as_matrix(); C=cc[3:6]; f=math.exp(cc[6]); d=np.stack([(arc[:,0]-W[0]/2)/f,(arc[:,1]-W[1]/2)/f,np.ones(len(arc))],1)@R; t=((N[:3]-C)@nz)/(d@nz); return C+t[:,None]*d
def res4(p,det=False):
    XA,XB=arc3(p[:7],(1920,1280),arcN,p[13:19]),arc3(p[19:26],WH,H["arc"],p[13:19]); pa,pb=prof(XA),prof(XB); q=res3(p,det)
    # les deux arcs coincident
    e_=np.interp(XB[:,1],XA[::-1,1],XA[::-1,2])-XB[:,2]
    Rn=Rn_(p[16:19]); m=prof(PTF@Rn.T+p[13:16])
    if det: print("  arc N",np.round(pa,2).tolist()); print("  arc H",np.round(pb,2).tolist(),"ecart avant arrière N/H",np.round(e_,2).tolist()); print("  marge feu max %.2f"%m.max())
    return np.r_[q,(pa+.14)/.10,(pb+.14)/.10,e_/.1,np.maximum(m+.10,0)/.05]
PTF=np.array([(.885-.885*math.cos(rad(a)),.885*math.sin(rad(a)),h) for a in np.linspace(-90,90,9) for h in (0,.43)]+[inc_(s,z,.16) for s,z in ((.05,.82),(.05,-.82),(1.0,.82),(1.0,-.82),(1.69,.5),(1.69,-.5))]+[(3.63,z,2.0) for z in (.54,-.54)]+[(1.45,z,2.0) for z in (.54,-.54)]+[(x_,z,2.33) for x_ in (3.82,3.97) for z in (.5,-.5)]+[(3.26,z,.38) for z in (.88,-.88)])
if __name__=="__main__":
    p0=np.load(sys.argv[2]+"/trois.npy"); s=least_squares(res4,p0,loss="soft_l1",x_scale=XS,max_nfev=100); x=s.x; print("ENSEMBLE cout %.1f"%s.cost,"N: f %.0f"%math.exp(x[6]),np.round(x[3:6],1),"phare",np.round(x[7:10],2),np.round(np.degrees(x[10:13]),1),"feu",np.round(x[13:16],2),np.round(np.degrees(x[16:19]),1),"H: f %.0f"%math.exp(x[25]),np.round(x[22:25],1),"dh %.3f"%x[26]); res4(x,True); np.save(sys.argv[2]+"/cinq.npy",x)

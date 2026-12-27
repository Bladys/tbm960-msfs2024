# contours leves dans les deux photos avec les cameras communes ; cloison ; ecarts au module
import sys, io, contextlib
src=open(sys.argv[2]+"/trois.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
x=np.load(sys.argv[2]+"/cinq.npy"); c,P,N,cH=x[:7],x[7:13],x[13:19],x[19:26]
json.dump(dict(c=c.tolist(),W=[1920,1280]),open(sys.argv[2]+"/n2pd_k.json","w")); json.dump(dict(c=cH.tolist(),W=[3840,2560]),open(sys.argv[2]+"/hahf_k.json","w"))
def aff(nom,q,v,ec_): print(nom,[(round(float(a),2),round(float(b),2),round(float(k),2)) for a,b,k in zip(q,v,ec_)])
def ecart(q,v,C,ferme=True): return dcourbe(np.stack([q,v],1),C,ferme)
qN,vN=lever(c,FEp); qH,vH=leverW(cH,H["fen"],WH); aff("FEN N",qN,vN,ecart(qN,vN,Fm)); aff("FEN H",qH,vH,ecart(qH,vH,Fm)); print("  N contre H (in)",np.round(dcourbe(np.stack([qH,vH],1),np.stack([qN,vN],1),True),2).tolist())
qN2,vN2=lever(c,JEp); qH2,vH2=leverW(cH,H["je"],WH); aff("JE N",qN2,vN2,ecart(qN2,vN2,Cm)); aff("JE H",qH2,vH2,ecart(qH2,vH2,Cm))
qN3,vN3=lever(c,JIp); qH3,vH3=leverW(cH,H["ji"],WH); aff("JI N",qN3,vN3,0*qN3); aff("JI H",qH3,vH3,0*qH3)
q4,v4=lever(c,VI); q5_,v5_=leverW(cH,H["vis"],WH); aff("VIS N",q4,v4,0*q4); aff("VIS H",q5_,v5_,0*q5_)
# cloison : arc leve a la profondeur d sous la peau, dans N, compare a l'arc de H
arcN=np.array([(995,535),(975,558),(955,590),(944,622),(940,650),(941,675),(945,700),(953,725),(965,745),(988,770),(1018,793)],float)
def leverd(cc,px,W,d,n=6):
    global WN
    w=WN; WN=W
    try:
        q,v=lever(cc,px)
        for _ in range(n):
            X=S3(q,v); Nn=nm(q,v); I=proj(cc,X-d*Nn,W); I0=proj(cc,X,W); q,v=lever(cc,px-(I-I0))
        return S3(q,v)-d*nm(q,v)
    finally: WN=w
for d in (.05,.12,.25,.4,.6,.8):
    X=leverd(c,arcN,(1920,1280),d); Y=leverd(cH,H["arc"],WH,d); e1=dcourbe(H["arc"],proj(cH,X,WH)); 
    A=np.vstack([X,Y]); m=A.mean(0); u,s_,vt=np.linalg.svd(A-m); n=vt[2]*np.sign(vt[2][0]); print("prof %.2f arc N vu dans H, ecart px"%d,np.round(e1,1).tolist(),"| plan n",np.round(n,3),"x a (y 4, a -138) %.2f"%(m[0]-((4-m[1])*n[1]+(-138-m[2])*n[2])/n[0]),"ecart au plan N",np.round((X-m)@n,2).tolist(),"H",np.round((Y-m)@n,2).tolist())
Rn=Rn_(N[3:]); print("feu axes X",np.round(Rn[:,0],4).tolist(),"Y",np.round(Rn[:,1],4).tolist(),"Z",np.round(Rn[:,2],4).tolist(),"o",np.round(N[:3],3).tolist()); print("phare",np.round(P[:3],3).tolist(),"lacet site roulis",np.round(np.degrees(P[3:]),2).tolist())
nz=Rn[:,2]
for nom,cc,W,arc in (("N",c,(1920,1280),arcN),("H",cH,WH,H["arc"])):
    R=Ro.from_rotvec(cc[:3]).as_matrix(); C=cc[3:6]; f=math.exp(cc[6]); d=np.stack([(arc[:,0]-W[0]/2)/f,(arc[:,1]-W[1]/2)/f,np.ones(len(arc))],1)@R
    for dz in (0,):
        t=((N[:3]+dz*nz-C)@nz)/(d@nz); X=C+t[:,None]*d; print("arc dans le plan du socle",nom,np.round(X,2).tolist(),"prof",np.round(prof(X),2).tolist())
pts=np.array([(.885-.885*math.cos(rad(a)),.885*math.sin(rad(a)),h) for a in np.linspace(-90,90,9) for h in (0,.43)]+[inc_(s,z,.16) for s,z in ((.05,.82),(.05,-.82),(1.0,.82),(1.0,-.82),(1.69,.5),(1.69,-.5))]+[(3.63,z,2.0) for z in (.54,-.54)]+[(1.45,z,2.0) for z in (.54,-.54)]+[(x_,z,2.33) for x_ in (3.82,3.97) for z in (.5,-.5)]+[(3.26,z,.38) for z in (.88,-.88)]); print("marges feu",np.round(prof(pts@Rn.T+N[:3]),2).tolist()); print("marges phare max",prof(coins@Rphare(*P[3:]).T+P[:3]).max().round(2),np.round(prof(coins@Rphare(*P[3:]).T+P[:3]),2).tolist())

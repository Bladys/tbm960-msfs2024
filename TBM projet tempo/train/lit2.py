import json,math,sys,numpy as np
from scipy.spatial.transform import Rotation as Rot
import cotes_photos as Q, cal_g as G
J=json.load(open("faisceau2.json")); v=np.array(J["v"]); NB=J["NB"]; NN=10
cam={k:v[NB+NN*i:NB+NN*(i+1)] for i,k in enumerate(("aopa","n961","fhahf"))}; C={"aopa":(4043/2,6061/2),"n961":(3000,2000),"fhahf":(2951,1040.5)}
YA,ZA=-10.03,.29   # essieu dans le repere brut
def P(k,m,axe,val,brut=False):
    """rayon du pixel m coupe par le plan axe=val ; coordonnees rendues avec l'essieu en Y=0 (jambe de la video)"""
    w=cam[k]; R=Rot.from_rotvec(w[:3]); c=-R.inv().apply(w[3:6]); d=R.inv().apply(np.r_[(np.asarray(m,float)-C[k])/(w[6]*1000),1.0]); o=np.array([0,YA,0]); val=val+(YA if axe==1 else 0); t=(val-c[axe])/d[axe]; return c+t*d-o
if __name__=="__main__":
    # placement dans l'avion par la photo de gauche
    vg=np.array(json.load(open("cam_G.json"))); cg,p=G.cam_de(vg,"G"); w=cam["fhahf"]; Rl=Rot.from_rotvec(w[:3]).as_matrix(); tl=w[3:6]
    # point avion X = c + Rg^T (Rl x + tl)
    T=lambda x: cg.c+cg.R.T@(Rl@np.asarray(x,float)+tl)
    Rt=cg.R.T@Rl; print("rotation jambe->avion\n",np.round(Rt,3)); print("inclinaison vers l'arriere %.2f deg, roulis %.2f, lacet %.2f"%(math.degrees(math.atan2(-Rt[2,1],Rt[1,1])),math.degrees(math.atan2(Rt[0,1],Rt[1,1])),math.degrees(math.atan2(Rt[0,2],Rt[2,2]))))
    print("essieu dans l'avion",np.round(T([0,YA+w[8],ZA]),2)," glissement",round(w[8],2))
    # inclinaison par ajustement plan (a,y) en supposant x connu
    pts={"UL":((1.89,3.52,2.26),(980+452*400/1172,1700+603*400/1172)),"LL":((1.91,-1.02,2.51),(980+404*400/1172,1700+738*400/1172)),"WC":((2.21,YA,ZA),(980+241*650/1172,1650+726*650/1172)),"PA":((.53,6.68,-2.61),(980+634*400/1172,1700+544*400/1172)),"GA":((2.04,4.5,-5.01),(980+687*400/1172,1700+632*400/1172))}
    A=[];B=[]
    for n,(x,m) in pts.items():
        r=cg.plan(m,x[0]); A.append([x[2],x[1]]); B.append([r[2],r[1]])
    A=np.array(A);B=np.array(B); a0=A.mean(0);b0=B.mean(0); H=(A-a0).T@(B-b0); th=math.atan2(H[0,1]-H[1,0],H[0,0]+H[1,1]); c,s=math.cos(th),math.sin(th); R2=np.array([[c,-s],[s,c]]); k=np.trace((B-b0).T@((A-a0)@R2.T))/((A-a0)**2).sum(); print("ajustement plan : inclinaison %.2f deg, echelle %.4f, ecarts"%(math.degrees(th),k),np.round((B-b0)-k*(A-a0)@R2.T,2).tolist()); ax=b0+k*R2@(np.array([ZA,YA])-a0); print("essieu a,y",np.round(ax,2))

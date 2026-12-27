# contours releves sous la camera de l'ajustement commun, compares aux contours du module ; cloison
import sys, io, contextlib
src=open(sys.argv[2]+"/joint.py",encoding="utf-8").read(); src=src[:src.index('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
x=np.load(sys.argv[2]+"/joint.npy"); c=x[:7]; P,N=x[7:13],x[13:19]; print("camera",np.round(c,3))
q,v=lever(c,FEp); er=np.linalg.norm(proj(c,S3(q,v),WN)-FEp,axis=1); print("FENETRE (px, q, v, err px, ecart au module)")
def ec(Q,C): 
    s=dcourbe(Q,C,True); return s
s=ec(np.stack([q,v],1),Fm); print([(round(float(a),2),round(float(b),2),round(float(e),1),round(float(k),2)) for a,b,e,k in zip(q,v,er,s)])
q2,v2=lever(c,JEp); er=np.linalg.norm(proj(c,S3(q2,v2),WN)-JEp,axis=1); print("JOINT EXT"); print([(round(float(a),2),round(float(b),2),round(float(e),1),round(float(k),2)) for a,b,e,k in zip(q2,v2,er,ec(np.stack([q2,v2],1),Cm))])
q3,v3=lever(c,JIp); er=np.linalg.norm(proj(c,S3(q3,v3),WN)-JIp,axis=1); print("JOINT INT"); print([(round(float(a),2),round(float(b),2),round(float(e),1)) for a,b,e in zip(q3,v3,er)])
q4,v4=lever(c,VI); er=np.linalg.norm(proj(c,S3(q4,v4),WN)-VI,axis=1); print("VIS"); print([(round(float(a),2),round(float(b),2),round(float(e),1)) for a,b,e in zip(q4,v4,er)])
Rn=Rn_(N[3:]); nz=Rn[:,2]; R=Ro.from_rotvec(c[:3]).as_matrix(); C=c[3:6]; f=math.exp(c[6]); 
arc=np.array([(995,535),(975,558),(955,590),(944,622),(940,650),(941,675),(945,700),(953,725),(965,745),(988,770),(1018,793)],float); d=np.stack([(arc[:,0]-WN[0]/2)/f,(arc[:,1]-WN[1]/2)/f,np.ones(len(arc))],1)@R; t=((N[:3]-C)@nz)/(d@nz); X=C+t[:,None]*d; print("cloison : normale",np.round(nz,3),"origine",np.round(N[:3],2)); print(np.c_[arc,X,prof(X)].round(2).tolist())
# section de la peau par le plan de la cloison (hauteur, avance) et arc
Y=np.array([0,1.0,0]); Y=Y-(Y@nz)*nz; Y/=np.linalg.norm(Y); A=np.cross(nz,Y); A=A if A[2]>0 else -A; print("arc (hauteur, avance) depuis le socle du feu :",np.stack([(X-N[:3])@Y,(X-N[:3])@A],1).round(2).tolist())
print("rot feu",np.round(np.degrees(N[3:]),1),"axes X",np.round(Rn[:,0],3),"Y",np.round(Rn[:,1],3),"Z",np.round(Rn[:,2],3)); print("phare",np.round(P[:3],3),np.round(np.degrees(P[3:]),2)); 
an=np.linspace(-90,90,9); pts=np.array([(.885-.885*math.cos(rad(a)),.885*math.sin(rad(a)),h) for a in an for h in (0,.43)]+[inc_(s,z,.12) for s,z in ((.05,.82),(.05,-.82),(1.0,.82),(1.0,-.82),(1.69,.5),(1.69,-.5))]+[(3.63,z,1.95) for z in (.54,-.54)]+[(1.45,z,1.95) for z in (.54,-.54)]+[(x_,z,2.33) for x_ in (3.82,3.97) for z in (.5,-.5)]+[(3.26,z,.38) for z in (.88,-.88)]); print("marges feu",prof(pts@Rn.T+N[:3]).max().round(2)); print("marges phare",prof(coins@Rphare(*P[3:]).T+P[:3]).round(2).tolist())
json.dump(dict(c=c.tolist(),W=list(WN)),open(sys.argv[2]+"/n2pd_j.json","w"))

import sys; sys.path.insert(0,sys.argv[2]); import mes,numpy as np; K=mes.K; np.set_printoptions(precision=2,suppress=True)
def bilan(P,N,l,e,nom):
    p=K.sangle(P,N,l,e); n=len(P); G=p.v[:4*n].reshape(n,4,3); bad=[]
    for k,f in enumerate(p.f[:4*(n-1)]):
        i=k//4; c=G[i:i+2].reshape(-1,3).mean(0); q=p.v[list(f)]; nr=np.cross(q[2]-q[0],q[3]-q[1]); d=nr@(q.mean(0)-c); 
        if d<0: bad.append((i,k%4,round(float(np.linalg.norm(nr)/2),2),q.mean(0)))
    print(nom,len(p.f),"faces ; a l'envers :",bad)
o=K.sangle
def esp(P,N,l=1.75,e=.07,fin="garniture_grise",fin2=None):
    P=np.asarray(P,float); r=o(P,N,l,e,fin,fin2); n=len(P); G=r.v[:4*n].reshape(n,4,3)
    for k,f in enumerate(r.f[:4*(n-1)]):
        i=k//4; c=G[i:i+2].reshape(-1,3).mean(0); q=r.v[list(f)]; nr=np.cross(q[2]-q[0],q[3]-q[1]); a=np.linalg.norm(nr)/2
        if nr@(q.mean(0)-c)<0: BAD.append((n,i,k%4,round(float(a),3),q.mean(0)))
    TOT.append(4*(n-1)); return r
K.sangle=esp; BAD,TOT=[],[]
for nom,f in (("passagers",K.sieges_passagers),("pilotes",K.sieges_pilotes),("filet",K.filet)):
    BAD.clear(); TOT.clear(); f(); print(nom,sum(TOT),"carreaux, a l'envers",len(BAD)); [print("   ",b) for b in BAD]

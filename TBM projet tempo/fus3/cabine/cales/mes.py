"""mesures dans H avec les trois cameras ajustees ensemble (ajuste.json) : p17, dh, ho"""
import json, numpy as np, math, os
import porte_inv as PI
from scipy.spatial.transform import Rotation as Ro
from cale import cam as _cam0
S,F=PI.S,PI.F; ICI=os.path.dirname(os.path.abspath(__file__))+"/"; C=(762.,427.)
_v=np.array(json.load(open(ICI+"ajuste.json"))); P17=_v[:10]; PV={"dh":_v[10:17],"ho":_v[17:24]}; VUE={"dh":"dh_cabine","ho":"ho_cabine"}
O17,r17,u17,z17,f17=_cam0(P17[:7])
def ray(n,q):
    if n=="p17":
        a,b=q[0]-C[0]-P17[9],q[1]-C[1]-P17[8]; s=1.0
        for _ in range(15): rr=(a*a+b*b)*s*s/762.**2; s=1/(1+P17[7]*rr)
        d=z17+a*s/f17*r17-b*s/f17*u17; return O17,d/np.linalg.norm(d)
    p=PV[n]; g,c=PI.cam(VUE[n]); R=Ro.from_rotvec(p[3:6]).as_matrix()@np.array(c["R"]); f=c["f"]*(1+p[6]); k=g["w"]/1200; u=g["x0"]+k*q[0]; v=g["y0"]+k*q[1]; d=np.array([(u-c["w"]/2)/f,(v-c["h"]/2)/f,1.0])@R; return np.array(c["pos"])+p[:3],d/np.linalg.norm(d)
def proj(n,P):
    P=np.atleast_2d(np.asarray(P,float))
    if n=="p17": q=P-O17; w=q@z17; a,b=f17*(q@r17)/w,-f17*(q@u17)/w; k=1+P17[7]*(a*a+b*b)/762.**2; return np.stack([C[0]+P17[9]+a*k,C[1]+P17[8]+b*k],1)
    p=PV[n]; g,c=PI.cam(VUE[n]); R=Ro.from_rotvec(p[3:6]).as_matrix()@np.array(c["R"]); X=(P-(np.array(c["pos"])+p[:3]))@R.T; f=c["f"]*(1+p[6]); k=g["w"]/1200; return np.stack([(c["w"]/2+f*X[:,0]/X[:,2]-g["x0"])/k,(c["h"]/2+f*X[:,1]/X[:,2]-g["y0"])/k],1)
def _i(n,q,i,v): o,d=ray(n,q); return o+(v-o[i])/d[i]*d
def sx(n,q,x): return _i(n,q,0,x)
def sy(n,q,y): return _i(n,q,1,y)
def sa(n,q,a): return _i(n,q,2,a)
def plan(n,q,P,N): o,d=ray(n,q); N=np.asarray(N,float); return o+((np.asarray(P,float)-o)@N)/(d@N)*d
def croise(**k):
    A=np.zeros((3,3)); b=np.zeros(3); L=[ray(n,q) for n,q in k.items()]
    for o,d in L: M=np.eye(3)-np.outer(d,d); A+=M; b+=M@o
    P=np.linalg.solve(A,b); return P,round(max(float(np.linalg.norm((np.eye(3)-np.outer(d,d))@(P-o))) for o,d in L),2)
_G={}
def _grille(a):
    a=round(float(a)*2)/2
    if a not in _G: th=np.linspace(-112,112,449); _G[a]=np.asarray(S.point(th,np.full(449,a),0.))[:,:2]
    return _G[a]
def prof(P):
    G=_grille(P[2]); e=np.asarray(P[:2])-G; i=int(np.linalg.norm(e,axis=1).argmin()); c=np.array([0,8.]); s=np.sign(np.linalg.norm(np.asarray(P[:2])-c)-np.linalg.norm(G[i]-c)); return float(s*np.linalg.norm(e[i]))
def paroi(n,q,d,t0=5.,t1=140.,N=700):
    """premiere sortie du rayon a la profondeur d (negative dedans)"""
    o,di=ray(n,q); L=np.linspace(t0,t1,N); P=o+L[:,None]*di; g=np.array([prof(p) if -272<p[2]<-95 else 99. for p in P]); i=np.nonzero(g>d)[0]; i=[k for k in i if k>0 and g[k-1]<=d]
    if not len(i): return P[-1]*np.nan
    i=i[0]; t=(d-g[i-1])/(g[i]-g[i-1]); return P[i-1]+t*(P[i]-P[i-1])
if __name__=="__main__":
    np.set_printoptions(precision=2,suppress=True)
    for n,k in (("crochet filet D",dict(p17=(649,292),dh=(617,328))),("renvoi AR D",dict(p17=(620,362),dh=(526,422))),("renvoi AR D",dict(p17=(620,362),ho=(630,444))),("renvoi AR G",dict(p17=(907,362),dh=(735,413))),("renvoi AR G",dict(p17=(907,362),ho=(785,440))),
                ("coiffe accoudoir",dict(p17=(762,370),dh=(612,428))),("coiffe accoudoir",dict(p17=(762,370),ho=(695,449))),("haut tete AR D",dict(p17=(673,326),dh=(590,377))),("haut tete AR G",dict(p17=(848,326),dh=(712,373))),("haut tete AR D",dict(p17=(673,326),ho=(685,394)))):
        P,e=croise(**k); print(n,list(k),P,"ecart",e,"prof",round(prof(P),2))
    print("ho : assise AR G, passepoil avant (x=18,5)",[sx("ho",q,18.5) for q in ((527,681),(528,672),(535,657),(560,650),(640,652))])
    print("ho : dossier AR D bord gauche (x=-18)",[sx("ho",q,-18.) for q in ((569,629),(595,519),(610,470),(623,449))]); print("dh : dossier AR D bord gauche (x=-18)",[sx("dh",q,-18.) for q in ((465,540),(487,500),(497,460),(500,440),(515,425))])
    for A in (-236,-238,-239,-240,-241):
        B={"p17":[(589,370),(598,334),(620,304),(646,278),(678,262)],"p17g":[(945,390),(930,350),(917.5,317.5),(887.5,283.7),(850,262.5)],"dh":[(590.6,294.4),(562.8,316.7),(548.9,341.7),(536.4,372.2),(529.4,402.8)],"ho":[(687,304.8),(670.5,327.4),(658.6,353.6),(651.4,379.8),(646.7,398.8)]}
        print("arche",A,{n:[(round(float(P[0]),1),round(float(P[1]),1),round(prof(P),2)) for P in (sa(n[:3] if n[0]=="p" else n,q,A) for q in L)] for n,L in B.items()})

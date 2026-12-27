"""vis relevees sur N330KT (cote gauche)"""
from visp import *
import json
A2=[(13,1048),(120,943),(223,835),(317,727),(424,629),(512,521),(601,422),(691,320),(782,219),(857,121)]; B2=[(178,1140),(305,1022),(373,884),(440,789),(607,612),(770,437),(924,264)]
A1=[(75,1093),(188,963),(303,838),(400,710),(510,590),(605,470),(775,245)]; B1=[(290,1112),(482,890),(652,667),(822,460)]
def R_(v,k,x0,y0,L,dx,dy,aff=1.503): return [rayon(v,x0+x*aff/k,y0+y*aff/k,dx,dy) for x,y in L]
def ec(nom,R):
    kk,C=F.contour(nom); C=T.serre(T.direct(C),.05,.05); W=T._dehors(C); q=kk.de_points(np.array(R)); o=[]
    for p in q: d=p-C; i=int((d*d).sum(1).argmin()); o.append(float(d[i]@W[i]))
    return o
def montre(t,R,nom):
    print(t); e=ec(nom,R)
    for i,r in enumerate(R): print("   (%.2f %.2f %.2f) e %.2f pas %s"%(*r,e[i],"%.2f"%np.linalg.norm(R[i+1]-r) if i+1<len(R) else "-"))
if __name__=="__main__":
    for dx in (12,):
        montre("verre, zkt_pb dx %d"%dx,R_("zkt_pb",3.2609,640,280,A2,dx,0),"pare_brise_g"); montre("verre, zkt_vp dx %d"%dx,R_("zkt_vp",5.7692,180,110,A1,dx,-1),"pare_brise_g")
    for dx in (12,4):
        montre("porte, zkt_pb dx %d"%dx,R_("zkt_pb",3.2609,640,280,B2,dx,0),"pilote"); montre("porte, zkt_vp dx %d"%dx,R_("zkt_vp",5.7692,180,110,B1,dx,-1),"pilote")
    VI=np.array(json.load(open(V+"vis_h.json"))); m=VI[:154]; g=m[(m[:,0]>17)&(m[:,2]<-101)&(m[:,2]>-134)]; e=np.array(ec("pare_brise_g",g)); o=np.argsort(-g[:,2])
    print("modele : rangee du verre"); L=[g[i] for i in o if e[i]<.75]; montre("",L,"pare_brise_g"); print("modele : rangee de la porte"); L=[g[i] for i in o if e[i]>=.75]; montre("",L,"pilote")

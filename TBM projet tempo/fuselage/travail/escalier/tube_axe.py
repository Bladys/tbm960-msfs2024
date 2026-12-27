# axe du tube deploye d'apres les milieux des deux bords ; F-HAHF et N960DH, N2PD en temoin
import sys; sys.path.insert(0,".")
import numpy as np
import pj, mouv_fus_escalier as K
from tube_bords import SRC
A,B=np.array([*K.R_RAC,K.A_R]),np.array([*K.R_BOUT,K.A_R]); d=(B-A)/np.linalg.norm(B-A)
M={"fhahf651":[(1.5,.125),(4,.19),(7,.24),(10,.315),(13,.365),(16,.40),(18,.435)],"n960dh":[(1.5,-.17),(10,-.01),(13,0),(16,.03),(18,.065)],"n2_H":[(.6,-.05),(2,.07),(3.5,.155),(4.6,.205)]}
def cible(ph):
    c=pj.C[ph]; R=[]
    for s,e in M[ph]:
        P=A+s*d; q0,q1=pj.px(ph,np.array([P-.2*d,P+.2*d])); t=(q1-q0)/np.linalg.norm(q1-q0); n=np.array([-t[1],t[0]]); ech=c["f"]/abs((P-np.array(c["pos"]))@np.array(c["R"])[2]); R.append((pj.px(ph,P)[0]+n*e*ech,ech))
    return R
def droite(p): return np.array([25.86,p[0],p[1]]),np.array([41.40,p[2],p[3]])
def res(p,phs,poids=1):
    a,b=droite(p); r=[]
    for ph in phs:
        q=pj.px(ph,np.array([a,b])); t=(q[1]-q[0])/np.linalg.norm(q[1]-q[0]); n=np.array([-t[1],t[0]])
        r+=[((m-q[0])@n)/e for m,e in cible(ph)]
    return np.array(r)
def moindre(phs,p0,libres=(0,1,2,3)):
    p=np.array(p0,float); L=list(libres)
    for _ in range(30):
        r=res(p,phs); J=np.stack([(res(p+np.eye(4)[i]*1e-3,phs)-r)/1e-3 for i in L],1); dp=np.linalg.lstsq(J,-r,rcond=None)[0]; p[L]+=dp
        if abs(dp).max()<1e-7: break
    return p
p0=[8.69,K.A_R,-2.62,K.A_R]
print("actuel",{ph:np.round(res(p0,[ph]),3).tolist() for ph in M})
p=moindre(["fhahf651","n960dh"],p0); print("deux 960, 4 inconnues  y,a racine ; y,a bout :",np.round(p,3),{ph:np.round(res(p,[ph]),3).tolist() for ph in M})
def res3(p3,phs): return res([p3[0],p3[2],p3[1],p3[2]],phs)
q=np.array([8.69,-2.62,K.A_R])
for _ in range(30):
    r=res3(q,["fhahf651","n960dh"]); J=np.stack([(res3(q+np.eye(3)[i]*1e-3,["fhahf651","n960dh"])-r)/1e-3 for i in range(3)],1); q+=np.linalg.lstsq(J,-r,rcond=None)[0]
print("plan a constant        y racine, y bout, a :",np.round(q,3),{ph:np.round(res3(q,[ph]),3).tolist() for ph in M})
for ph in ("fhahf651","n960dh"):
    q1=np.array([8.69,-2.62]); 
    for _ in range(20):
        g=lambda u:res([u[0],K.A_R,u[1],K.A_R],[ph]); r=g(q1); J=np.stack([(g(q1+np.eye(2)[i]*1e-3)-r)/1e-3 for i in range(2)],1); q1+=np.linalg.lstsq(J,-r,rcond=None)[0]
    print("seule",ph,"a impose",K.A_R,": y racine, y bout",np.round(q1,3),np.round(g(q1),3).tolist())
print("---- a impose, combinaisons : y racine (x 25,86), y bout (x 41,40), angle")
def deux(phs,a=K.A_R):
    q=np.array([8.69,-2.62])
    for _ in range(25):
        g=lambda u:res([u[0],a,u[1],a],phs); r=g(q); J=np.stack([(g(q+np.eye(2)[i]*1e-3)-r)/1e-3 for i in range(2)],1); q+=np.linalg.lstsq(J,-r,rcond=None)[0]
    return q
for phs in (["fhahf651"],["n960dh"],["n2_H"],["fhahf651","n960dh"],["fhahf651","n960dh","n2_H"]):
    q=deux(phs); print(phs,np.round(q,2),"%.1f deg"%np.degrees(np.arctan2(q[0]-q[1],15.54)),{ph:np.round(res([q[0],K.A_R,q[1],K.A_R],[ph]),2).tolist() for ph in M})
for a in (-197.2,-196.9,-196.4,-196.1): print("a",a,{ph:np.round(deux([ph],a),2).tolist() for ph in M})

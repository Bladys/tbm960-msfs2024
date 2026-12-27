from m_cam import *
x=np.array(json.load(open(W+"travail/trappes/cam3l.json"))); DEG={1:x[7],-1:x[8]}
def rayonc(p):
    R=Rv(np.radians(x[:3]))@R0; t=t0+x[3:6]; f=f0*(1+x[6]); q=np.asarray(p,float)/1172*w0+o0; d=np.r_[(q-c0)/f,1.0]; return -R.T@t, (R.T@d)/np.linalg.norm(R.T@d)
def plan_b(p,c,b):
    """(u, v) au plan b = cst"""
    O,D=rayonc(p); M=np.linalg.inv(K.m_porte(c,DEG[c])); o,d=K._pt(M,O),M[:3,:3]@D; a=-45.05-b; t=(a-o[2])/d[2]; P=o+t*d; return K.x_charniere(a)-c*P[0], P[1]-K.y_ventre(a)
if __name__=="__main__":
    for c,n in ((1,"gauche"),(-1,"droite")):
        M=DAT[c]["M"]
        for b in (1.6,2.17,2.6): print(n,"crete avant, plan b=%.2f :"%b," ".join("(%.2f;%.2f)"%plan_b(p,c,b) for p in [M["ch"]]+M["crete"]+[M["cb"]]), " bord haut :"," ".join("(%.2f;%.2f)"%plan_b(p,c,b) for p in M["haut"]))
    print("pied avant gauche plan b=1.0 :"," ".join("(%.2f;%.2f)"%plan_b(p,1,1.0) for p in [(923,400),(924,450),(925,500),(925,550),(924,590)]))
    print("pied avant droite plan b=1.0 :"," ".join("(%.2f;%.2f)"%plan_b(p,-1,1.0) for p in [(104,415),(108,430),(112,450),(119,480),(125,505),(131,530),(138,560),(143,590)]))
    print("noir int gauche plan b=0 :"," ".join("(%.2f;%.3f)"%plan_b(p,1,0) for p in DAT[1]["M"]["noir_int"]))
    print("noir int droite plan b=0 :"," ".join("(%.2f;%.3f)"%plan_b(p,-1,0) for p in DAT[-1]["M"]["noir_int"]))

from m_cam2 import *
R_=lambda q: Rv(np.radians(x[:3]))@R0
def fixe(p,c,b):
    """(u, v) porte fermee / repere fixe, au plan b = cst"""
    O,D=rayonc(p); a=-45.05-b; t=(a-O[2])/D[2]; P=O+t*D; return K.x_charniere(a)-c*P[0], P[1]-K.y_ventre(a)
def fixe_x(p,c,u,b0=3.0):
    """(b, v) sur la paroi u = cst"""
    O,D=rayonc(p); t=40.0
    for _ in range(40): P=O+t*D; X=c*(K.x_charniere(P[2])-u); t+=(X-P[0])/D[0]
    P=O+t*D; return -45.05-P[2], P[1]-K.y_ventre(P[2])
if __name__=="__main__":
    for b in (2.8,3.2,3.6,4.0,4.6):
        print("EQ plan b %.1f"%b," ".join("%s(%.2f;%.2f)"%(n,*fixe(p,-1,b)) for n,p in dict(gh=(107,275),gb=(107,298),coupe=(118,319),dh=(144.5,275),dm=(144.5,300),db=(144.5,335),bas=(146,348),fente_g=(112,273),fente_d=(133,281),or_g=(107,278),or_d=(144,284)).items()))
    for b in (3.2,3.6,4.0,4.4,4.8):
        print("EQ boulon b %.1f"%b," ".join("%s(%.2f;%.2f)"%(n,*fixe(p,-1,b)) for n,p in dict(centre=(157,325),g=(151,325),d=(163,325),h=(157,313.5),b=(157,336),pointe=(173,325)).items()))
    for b in (1.8,2.2,2.6,3.0,3.4):
        print("EQ goujon b %.1f"%b," ".join("%s(%.2f;%.2f)"%(n,*fixe(p,-1,b)) for n,p in dict(haut=(100,272),bas=(102,302),g=(95,290),d=(106,290),epaul=(99,288)).items()))
    for b in (1.8,2.2,2.6,3.0):
        print("EQ lame fixe b %.1f"%b," ".join("%s(%.2f;%.2f)"%(n,*fixe(p,-1,b)) for n,p in dict(dh=(95,263),dm=(96,280),db=(98,298),dbb=(105,312),dbas=(113,325)).items()))
    print("EQ paroi u=-.04 lame fixe (b;v):"," ".join("%s(%.2f;%.2f)"%(n,*fixe_x(p,-1,-.04)) for n,p in dict(dh=(95,263),dm=(96,280),db=(98,298),dbb=(105,312),dbas=(113,325),dbas2=(115,340)).items()))
    print("EQ paroi u=-.04 lame fixe gauche (b;v):"," ".join("%s(%.2f;%.2f)"%(n,*fixe_x(p,1,-.04)) for n,p in dict(h=(902,238),m=(906,260),m2=(910,280),b=(908.5,300)).items()))

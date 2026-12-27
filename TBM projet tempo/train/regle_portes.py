import sys,math,numpy as np
sys.path.insert(0,"."); sys.dont_write_bytecode=True
import cotes_train as K
def jeux():
    pire={}
    for k in np.linspace(0,.5,161):
        M=K.etat(k,-K.DETENTE); e=K._pt(M["COULISSANT"],K.t(*K.AXE)); al=np.linspace(0,2*math.pi,181)
        for c,n in ((1,"G"),(-1,"D")):
            I=np.linalg.inv(M["PORTE_"+n]@K.m_porte(c,K.OUVERT_G if c>0 else K.OUVERT_D))
            for xx,rr in ((K.PNEU["x_epaule"],6.75),(K.PNEU["demi_largeur"],5.6),(0,K.R_LIBRE)):
                Q=np.stack([np.full(181,c*xx),e[1]+rr*np.sin(al),e[2]+rr*np.cos(al)],1); L=(I[:3,:3]@Q.T).T+I[:3,3]; m=(L[:,2]<K.A_AVANT)&(L[:,2]>K.A_ARRIERE)&(c*L[:,0]>0)&(c*L[:,0]<K.x_charniere(-70))
                if m.any():
                    d=float((L[m,1]-np.array([K.y_ventre(a) for a in L[m,2]])-K.EP_PORTE).min())
                    if d>-3 and d<pire.get(n,(9,))[0]: pire[n]=(round(d,2),round(float(k),3),round(K.angle_jambe(k),1))
    return pire
for eng in (75,78,80,82,84,86):
    K.ENGAGE=eng; K.COURSE_ARBRE=K._incl_came(K.RENTREE)-K._incl_came(eng); K.MANIVELLE={1:K._regle(1,K.OUVERT_G),-1:K._regle(-1,K.OUVERT_D)}
    print(eng,"course %.1f"%K.COURSE_ARBRE,"r %.2f %.2f"%(K.MANIVELLE[1][0],K.MANIVELLE[-1][0]),jeux(),"porte a k .05/.1:",round(K.angle_porte(1,K.angle_arbre(K.angle_jambe(.05))),1),round(K.angle_porte(1,K.angle_arbre(K.angle_jambe(.1))),1))

import numpy as np, json, sys
sys.path.insert(0,"."); from cale import cam
np.set_printoptions(precision=2,suppress=True)
p=json.load(open("cam_ml2.json")); o,r,u,z,f=cam(p); c=(950,607)
def ray(q): d=z+(q[0]-c[0])/f*r-(q[1]-c[1])/f*u; return o,d
def pj(P): q=np.atleast_2d(np.asarray(P,float))-o; w=q@z; return np.stack([c[0]+f*(q@r)/w,c[1]-f*(q@u)/w],1)
def en(q,i,v): o_,d=ray(q); return o_+(v-o_[i])/d[i]*d
if __name__=="__main__":
    print("camera",o,"regard",z)
    # pixels lus dans im/ml_pied.jpg (recadrage 600,850 x1.789)
    k=1700/950; A=lambda x,y:(600+x/k,850+y/k)
    P={"bas nez G cote ext":A(170,370),"bas nez G int":A(860,250),"bas nez G milieu":A(420,360),"jambe ext g":A(165,640),"jambe ext d":A(240,640),"jambe int g":A(662,480),"jambe int d":A(755,420),"poche haut g":A(245,480),"poche haut d":A(655,420),"USB G":A(787,200),"plaque int bas":A(965,210),"plaque int haut":A(890,65),"nez D bas":A(1150,190)}
    for n,q in P.items(): print("%-22s"%n,np.round(q),"a=-200",en(q,2,-200.),"a=-196",en(q,2,-196.),"a=-194",en(q,2,-194.),"y=-15.6",en(q,1,-15.6))
    # controle : hublots, table
    import cotes_fuselage as F, surface_fuselage as S
    for n in ("F2","R2","R1"):
        k_,C=F.contour(n); X=k_.point(C,-2.6); U=pj(X); print(n,"px",U.min(0),U.max(0))
    print("porte bord avant bas",pj([(22,-14,-196.),(22,0,-196.),(22,8,-196.),(16.5,-15.6,-200),(16.5,-13.8,-200)]))

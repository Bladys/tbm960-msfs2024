import sys; sys.argv=sys.argv[:1]; exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail/cab_pc.py",encoding="utf-8").read().split("ys=[")[0])
A=pts("PORTES_MESH","TBM960_PORTES_INT_GARNITURE",14); A=A[(A[:,0]>0)&(A[:,2]<-190)]; q,e=K.vers_carte(A); c=K.C("porte_cabine"); l,d=c.proche(q)
sec={"avant":(A[:,2]>-203)&(A[:,1]<29),"arriere":(A[:,2]<-233)&(A[:,1]<27),"haut":(A[:,1]>27)}
for s,g in sec.items():
    print("==",s)
    for x in range(20,80,5):
        k=g&(d>=x)&(d<x+5)&(e>-25)
        if k.sum()>2: print("ecart %2d..%2d mm : e min %6.1f med %6.1f max %6.1f  n %d"%(x,x+5,e[k].min(),np.median(e[k]),e[k].max(),k.sum()))

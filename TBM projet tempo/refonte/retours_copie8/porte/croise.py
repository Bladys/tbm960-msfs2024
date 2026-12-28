# croise.py : points de l'accoudoir par intersection des deux photos calees (p14 = N9xx de l'utilisateur, 964 = N964BL). courbe A (p14) x courbe B (964)
import sys; sys.argv=["x"]; sys.path[:0]=["refonte/retours_copie8/porte"]; from cale3 import *
w1=np.load("refonte/retours_copie8/porte/cale3_0.npy"); w2=np.load("refonte/retours_copie8/porte/cale964_0.npy")
def dense(L,n=200): L=np.array(L,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; t=np.linspace(0,s[-1],n); return np.c_[np.interp(t,s,L[:,0]),np.interp(t,s,L[:,1])]
def croise(nom,A,Bc,pas=12):
    A=dense(A,14); Bc=dense(Bc,500); o1,d1=rayon(w1,A); T=np.linspace(45,80,700); R=[]
    for d in d1:
        X=o1+d[None]*T[:,None]; q=proj(w2,X); D=((q[:,None]-Bc[None])**2).sum(2); i=np.unravel_index(D.argmin(),D.shape); e=np.sqrt(D[i]); x=X[i[0]]; qq,h=K.vers_carte(x[None])[:2]; R.append((round(float(x[2]),1),round(float(x[1]),2),round(float(np.ravel(h)[0]),0),round(float(e),1)))
    print(nom,"(a, y, saillie mm, ecart px)\n  ",R)
croise("arete haute de la joue",[(200,1942),(300,1850),(400,1755),(450,1705),(500,1652),(530,1630),(560,1615),(590,1611),(620,1620),(650,1636),(675,1641),(700,1636),(740,1605),(785,1568)],[(605,1290),(650,1230),(700,1158),(750,1095),(800,1030),(850,965),(900,895),(950,835),(1000,775),(1035,735),(1070,700),(1110,672),(1150,655),(1190,640),(1220,620),(1250,580)])
croise("pli haut",[(140,1850),(200,1797),(260,1745),(350,1665),(400,1625),(430,1606),(470,1592)],[(470,1235),(550,1130),(640,1015),(720,920),(780,860),(835,800),(900,745),(960,695),(1010,665),(1050,648),(1080,635)])
croise("bas de la joue",[(225,2008),(300,1945),(400,1860),(450,1815),(500,1770),(525,1753),(550,1749),(575,1756),(600,1772),(625,1785),(650,1789)],[(700,1240),(750,1165),(800,1105),(850,1035),(900,965),(950,905),(1000,840),(1040,795),(1080,770),(1120,757),(1165,745)])
for n,u1,u2 in (("ilot S (milieu)",(600,1560),(1120,590)),("fin arriere arete",(195,1945),(610,1288)),("fin arriere pli",(130,1855),(468,1235)),("bouche",(708,1472),(1228,440)),("fente centre",(672,1597),(1190,562))):
    o1,d1=rayon(w1,np.array([u1],float)); o2,d2=rayon(w2,np.array([u2],float)); d1=d1[0]; d2=d2[0]; M=np.array([[d1@d1,-d1@d2],[d1@d2,-d2@d2]]); t=np.linalg.solve(M,np.array([(o2-o1)@d1,(o2-o1)@d2])); a=o1+t[0]*d1; b=o2+t[1]*d2; m=(a+b)/2; print(n,"a,y",m[[2,1]].round(2),"x",m[0].round(2),"saillie",np.ravel(K.vers_carte(m[None])[1]).round(0),"ecart in",np.linalg.norm(a-b).round(2))
A=np.linspace(-141.5,-117,8); print("notre arete saillie EA",[(a,round(float(PP._pch(a,PP.YT)),2),round(float(PP._pch(a,PP.YB)),2),round(float(PP._pch(a,PP.EA)),0)) for a in A.round(1)])

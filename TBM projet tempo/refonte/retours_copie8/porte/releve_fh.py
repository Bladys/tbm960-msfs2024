# pixels des deux photos (F-HAHF calefh_0, p14 cale3_0) -> (a, y) sur la joue (x = arete) ou sur la peau S
import sys, numpy as np; src=open("refonte/retours_copie8/porte/releve.py",encoding="utf-8").read(); exec(src[:src.index("import peau as K")]); import peau as K, pieces6_porte8 as Q, pieces6_porte as PP
CAM={"fh":np.load(D+"calefh_0.npy"),"p14":np.load(D+"cale3_0.npy")}
def rayon(c,p): w=CAM[c]; R=rot(w[:3]); r=R.T@np.array([(p[0]-w[7])/w[6],(p[1]-w[8])/w[6],1.]); return w[3:6],r/np.linalg.norm(r)
def coupe(c,p,f,t0,t1,n=1500):
    o,r=rayon(c,p); t=np.linspace(t0,t1,n); L=o+r*t[:,None]; g=f(L); ok=(L[:,2]>-145)&(L[:,2]<-114)&(L[:,1]>-14)&(L[:,1]<30); k=np.flatnonzero((np.sign(g[1:])!=np.sign(g[:-1]))&ok[1:]&ok[:-1]&(np.abs(g[1:]-g[:-1])<3)); return L[k]
fj=lambda L:L[:,0]-Q._xe(np.clip(L[:,2],-142.9,-114.6))
def fS(L): q,e=K.vers_carte(L)[:2]; return np.ravel(e)/25.4
def fd(L): q,e=K.vers_carte(L)[:2]; return np.ravel(e)/25.4+CREUX
CREUX=0
h=lambda *L:[(290+.24*x,960+.24*y) for x,y in L]; ba=lambda *L:[(350+.25*x,1250+.25*y) for x,y in L]; ph=lambda *L:[(x/.9,1000+y/.9) for x,y in L]
J=[("fh","couture",h((400,1325),(560,1245),(780,1130),(960,1040),(1030,1040),(1110,1100),(1170,1180),(1230,1235),(1290,1255),(1400,1250)),fj),
 ("fh","arete rouleau",h((395,1270),(560,1190),(780,1080),(930,1000),(1000,995),(1060,1040),(1150,1150)),fj),
 ("fh","bas joue",ba((200,350),(330,285),(440,230),(560,160),(650,130),(720,160),(780,250),(830,330),(870,400),(960,395),(1070,375)),fj),
 ("p14","bas joue",ph((200,925),(290,850),(380,765),(440,705),(490,678),(530,685),(575,708),(610,695),(655,660),(705,610)),fj),
 ("p14","arete rouleau",ph((172,850),(260,775),(350,690),(440,605),(500,565),(540,565),(590,580),(630,570),(680,535)),fj),
 ("fh","bande (peau)",h((60,210),(130,430),(200,700),(270,930),(330,1150),(388,1355))+ba((190,350),(280,560),(340,700)),fS),
 ("p14","bande (peau)",ph((0,500),(50,650),(100,770),(160,860),(172,880)),fS),
 ("fh","joint bande",h((270,1375),(388,1360)),fS),("p14","joint bande",ph((120,908),(170,880)),fS),
 ("fh","poche",ba((200,360),(270,560),(340,710),(430,840),(500,925),(550,935),(590,890),(600,800),(602,680),(612,600),(650,575),(720,560),(800,535),(800,480),(775,390)),fS),
 ("p14","poche",ph((195,925),(235,1000),(280,1050),(330,1065),(375,1050),(405,1000),(415,940),(425,880),(445,845),(490,800),(535,775),(548,745),(545,712)),fS),
 ("fh","pli niche",ba((790,370),(850,440),(880,540),(940,720),(975,860),(1000,980),(1040,1150),(1070,1330),(1090,1500),(1110,1650)),fS),
 ("fh","bord avant porte",ba((1015,420),(1020,600),(1022,780),(1025,1050)),fS),
 ("p14","pli niche",ph((580,720),(605,820),(630,930),(645,1020),(662,1100)),fS),("p14","bord avant",ph((700,640),(700,760),(698,880),(690,980),(665,1070)),fS),
 ("p14","creux niche",ph((668,650),(665,740),(620,830)),fS),
 ("fh","ceinture",h((60,105),(280,180),(560,390),(800,590),(940,710),(1050,770),(1250,785)),fS)]
if __name__=="__main__":
    for c,n,L,f in J:
        r=[]; t0,t1=(60,130) if c=="fh" else (5,90)
        for p in L: k=coupe(c,p,f,t0,t1); r.append("%.1f/%.2f"%(k[-1][2],k[-1][1]) if len(k) else "-")
        print(c,n,":"," ".join(r))
    A=np.array([-141,-139,-137,-135,-133,-131,-129,-127,-125,-123,-121,-119,-117]); print("YT",Q._pch(A,Q.YT).round(2)); print("YB",Q._pch(A,Q.YB).round(2)); R_=K.C("porte_pilote")
    for y in (6,4,3,2,1,0,-2,-4): 
        a=np.linspace(-146,-134,600); d=-R_.proche(K.flanc(np.full(600,float(y)),a,1)[0])[1]; print("y",y,"bord ar",a[np.flatnonzero(d>0)[0]].round(2),"d36",a[np.flatnonzero(d>36)[0]].round(2),end=" | ")
        a=np.linspace(-122,-112,500); d=-R_.proche(K.flanc(np.full(500,float(y)),a,1)[0])[1]; print("bord av",a[np.flatnonzero(d>0)[-1]].round(2))

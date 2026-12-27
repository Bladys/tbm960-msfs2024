from q2 import *
nm=PA.norme; rp=PA.repere
N0=nm((.66,.06,-.75)); X0=nm((.42,-.86,.30))
def rotv(v,w):
    a=np.linalg.norm(w)
    if a<1e-9: return v
    k=w/a; return v*np.cos(a)+np.cross(k,v)*np.sin(a)+k*(k@v)*(1-np.cos(a))
def cadre(p): return rp(PA.C1+p[:3],rotv(N0,p[3:6]),rotv(X0,p[3:6]))
O={'865':[('j',117,550),('b',97,579),('a',107,460),('c',24,560),('k',180,615)],'906':[('j',602,538),('b',612,539.5),('a',588,492),('c',552,546.7),('k',654,564)],'877':[('j',52.5,404.5),('k',105,441)]}
S={'865':43,'906':22,'877':28}
def pts(p):
    M=cadre(p); return dict(j=PA._l(M,p[6],p[7],1.38),b=PA._l(M,p[6],p[7],p[8]),a=PA._l(M,-1.88,-1.255,1.35),c=PA._l(M,1.28,-1.255,1.35),k=PA._l(M,p[9],p[10],1.4))
p0=np.array([0,0,0,0,0,0,0,.53,4.5,.30,2.78]); sg=np.array([.15,.15,.15,.12,.12,.12,.5,.5,.25,.6,.6])
def res(p,det=False):
    P=pts(p); r=[]
    for n in O:
        for t,u,v in O[n]:
            q=pr(n,P[t][None])[0,:2]; r+=[(q[0]-u)/S[n]/.08,(q[1]-v)/S[n]/.08]
            if det: print(n,t,'ecart px',(q-np.array([u,v])).round(1))
    return np.array(r+list((p-p0)/sg))
p=p0.copy()
for it in range(25):
    r=res(p); J=np.stack([(res(p+np.eye(11)[i]*1e-4)-r)/1e-4 for i in range(11)],1); dp=np.linalg.lstsq(J,-r,rcond=None)[0]; p=p+dp
    if np.abs(dp).max()<1e-5: break
res(p,True); print('p',p.round(3)); print('N',rotv(N0,p[3:6]).round(3),'X',rotv(X0,p[3:6]).round(3),'C',(PA.C1+p[:3]).round(3),'s',round(-3.85-(PA.C1+p[:3])[2],3)); print('deg entre N',np.degrees(np.arccos(rotv(N0,p[3:6])@N0)).round(1),'X',np.degrees(np.arccos(rotv(X0,p[3:6])@X0)).round(1),'N ancien',np.degrees(np.arccos(rotv(N0,p[3:6])@PA.N1)).round(1))

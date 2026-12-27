from q2 import *
rp = PA.repere
N=PA.norme((.66,.06,-.75)); X=PA.norme((.42,-.86,.30)); M1=rp(PA.C1,N,X)
def cercle3(R,z,cx=0,cy=.53): return np.array([PA._l(M1,cx+R*np.cos(a),cy+R*np.sin(a),z) for a in np.linspace(0,2*np.pi,36)])
for n in ('865','906','877','873'):
    c=pr(n,cercle3(1.5,1.38))[:,:2]; e=pr(n,cercle3(1.02,4.5))[:,:2]; k=pr(n,np.array([PA._l(M1,.30,2.78,1.4),PA._l(M1,.30,2.78,2.4)]))[:,:2]
    co=pr(n,np.array([PA._l(M1,x,y,1.35) for x,y in ((-1.88,-1.255),(1.28,-1.255),(1.28,3.905),(-1.88,3.905))]))[:,:2]
    print(n,'joint x %d-%d y %d-%d'%(c[:,0].min(),c[:,0].max(),c[:,1].min(),c[:,1].max()),'bout x %d-%d y %d-%d'%(e[:,0].min(),e[:,0].max(),e[:,1].min(),e[:,1].max()),'conn',k.round(0).tolist(),'coins',co.round(0).tolist())
a, b = V(17.85, -4.0, 36.9), L(-.10, -3.32, -.45); d = PA.norme(b-a); u=np.array([0,1.,0])
def tb(P,n): return pr(n,np.array(P))[:,:2].round(0).tolist()
P=[a+d*1.9,a+d*4,b-d*3.2,b-d*1.7,b-d*.75,b]
for n in ('906','877','874','873'):
    try: print(n,tb(P,n),'col',tb([L(-.5,-3.3,0),L(.5,-3.3,0),L(0,-3.3,-.5),L(0,-3.3,.5)],n))
    except Exception as e: print(n,e)
H=PA._struts(1)['haut']
for ph in (5,20,33): print('tresse phi',ph,[ (s,)+tuple(pr('865',PA._sur_bras(H,s,ph,.895)[None])[0,:2].round(0)) for s in (54,55,56,57.5,59,61.15,63)])
print('bras dessus', [ (s,)+tuple(pr('865',PA._sur_bras(H,s,0,.64)[None])[0,:2].round(0)) for s in (54,55,56,57.5,59,61.15,63)])

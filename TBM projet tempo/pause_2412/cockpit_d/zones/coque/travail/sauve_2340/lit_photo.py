from cam import *
from noyau import *
def surf(k,uv,d,n=60,t0=8,t1=70):
    """intersection du rayon de la photo avec la surface a la distance d sous la peau"""
    o,D_=rayon(k,uv); R_=[]
    for e in D_:
        t=np.linspace(t0,t1,400); P=o+e*t[:,None]; q=sa(P); X=peau(q[:,0],q[:,1],0); N=norm_peau(q[:,0],q[:,1]); h=((P-X)*N).sum(1)-d; i=np.nonzero((h[:-1]<0)&(h[1:]>=0))[0]
        if len(i): j=i[0]; w=h[j]/(h[j]-h[j+1]); R_.append(P[j]+(P[j+1]-P[j])*w)
        else: R_.append([np.nan]*3)
    return np.array(R_)
def plan_(k,uv,p,n):
    o,D_=rayon(k,uv); p,n=np.asarray(p,float),np.asarray(n,float); return o+D_*(((p-o)@n)/(D_@n))[:,None]
if __name__=="__main__":
    e=3.125; z=lambda L:[(a*e,b*e) for a,b in L]
    print("bord avant du panneau plafond, a y=30 :", plan_("D",z([(330,165),(500,165),(800,150),(1100,165),(1290,165),(1330,100),(1370,10)]),(0,30,0),(0,1,0)).round(2).tolist())
    print("idem a y=30.6 :", plan_("D",z([(330,165),(500,165),(800,150),(1100,165),(1290,165),(1330,100),(1370,10)]),(0,30.6,0),(0,1,0)).round(2).tolist())
    print("bas de la face noire du panneau superieur (ctrl attendu -130.9):", plan_("D",z([(800,120)]),(0,30.2,0),(0,1,0)).round(2).tolist())
    print("montant : haut, larg, bas", plan_("D",z([(757,150),(845,150),(775,320),(825,320),(800,322)]),(0,0,-119),(0,0,1)).round(2).tolist())

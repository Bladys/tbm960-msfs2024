# n.v (degres au-dessus de l'horizon) vu de l'oeil du pilote : lignes x, colonnes profondeur sous S ; negatif = tourne le dos
import sys; import numpy as np, pieces6_prise as PR; IN=25.4; EYE=np.array([.32,.566,-3.62])/.0254
def carte(xs,zs,ordi=False):
    print("   z  "+" ".join("%5.0f"%z for z in zs))
    for x0 in xs:
        x=PR.XC+x0; v=np.linspace(.02,3.98,600); X=np.full(600,x); S=PR.surface(X,v); r=PR._repere(PR._lit(np.array([x])))
        if ordi:
            u=np.linspace(.01,.99,600); h=1e-3; f=lambda xx,uu: PR._hermite(PR._lit(xx),uu); S=f(X,u); N=PR._u(np.cross(f(X,u+h)-f(X,u-h),f(X+.05,u)-f(X-.05,u)))*PR._sens()
        else: N=PR.normale(X,v)
        z=-(S-r[0])@r[2][0]*IN; a=np.degrees(np.arcsin((N*PR._u(EYE-S)).sum(1))); print("%5.0f "%x0+" ".join("%5.1f"%np.interp(zz,z,a) for zz in zs))
if __name__=="__main__":
    for a,b in (eval(sys.argv[1]) if len(sys.argv)>1 else {}).items(): setattr(PR,a,b)
    for a,b in (eval(sys.argv[1]) if len(sys.argv)>1 else {}).items(): setattr(PR,a,b)
    for a,b in (eval(sys.argv[1]) if len(sys.argv)>1 else {}).items(): setattr(PR,a,b)
    zs=range(4,56,3); carte([-120],zs); print("ordinaire"); carte([-110,-90,-70,-40,0,60,110,140],zs,True); print("bossage"); carte(list(range(-140,-44,8))+list(range(50,170,8)),zs)

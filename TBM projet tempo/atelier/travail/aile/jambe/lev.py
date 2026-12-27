import numpy as np, cam_e as C
q=np.load('cam_e.npy'); p,am=q[:7],q[7]
def rayon(m):
    X=(850-m[0]-425)/p[6]; Y=(566.5-m[1])/p[6]; x,y,v=C.cadre(p); d=X*x+Y*y+v; return p[3:6],d
def plan_u(m,u): o,d=rayon(m); t=(u-o[0])/d[0]; return o+t*d
def rep(v):
    s=C.S(v); e=(s-C.H0)/np.linalg.norm(s-C.H0); w=np.cross([1.0,0,0],e); w=w if (w[2]>0 or w[1]>0) else -w; return e,w
for am in (.8,q[7]):
    e,w=rep(am); e0,w0=rep(0.0); print('enfoncement',am,'s',e,'w',w)
    for nom,m,us in (('levier racine',(420,476),(1.9,2.2)),('levier milieu',(402,474),(2.4,2.7)),('levier bout',(388,481),(2.8,3.0,3.2)),('tete sombre',(419,463),(1.9,2.3)),('bielle porte haut',(403,452),(2.6,)),('bielle porte milieu',(384,470),(3.5,4.2)),('collier bas',(395,545),(3.45,))):
        for u in us:
            P=plan_u(m,u); r=P-C.H0; a,b=r@e,r@w; R=C.H0+u*np.array([1.0,0,0])+a*e0+b*w0; print('  %-20s u %.1f -> (u,h,d)'%(nom,u),P.round(2),' compas (s,w) %.2f %.2f'%(a,b),' au repos h %.2f d %.2f'%(R[1],R[2]))

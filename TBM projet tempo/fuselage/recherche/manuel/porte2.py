s=open('porte.py').read(); i=s.index('best=None'); exec(s[:i])
win=win[(win[:,0]>52.4)&(win[:,0]<68.7)&(win[:,1]>184.9)&(win[:,1]<208.95)]
inner=np.array([(120.41,132+20)]) # placeholder
aft_in=np.array([(118.65,147.11),(120.31,151.55),(121.71,156.09),(122.61,160.6),(123.16,165.19),(123.52,169.36),(123.77,175.35),(123.79,181.44),(123.66,187.52),(123.28,192.78),(122.5,198.01)])
import itertools
def run(af,free,lab):
    global aft,W,H
    aft=af
    def R_(p):
        global W,H
        W,H=(p[8],p[9]) if free else (1.08,1.19)
        return res(p)
    lo=[50,np.radians(30),np.radians(15),np.radians(-6),-60,100,5.85,.78,.9,1.0]; hi=[90,np.radians(65),np.radians(50),np.radians(6),200,400,6.25,.985,1.35,1.4]
    best=None
    for S0,a0,e0 in itertools.product((64,72),(44,52),(29,36)):
        p0=np.array([S0,np.radians(a0),np.radians(e0),0.0,0,0,6.055,.91,1.08,1.19])
        q=proj(p0,np.array([[5.785,Yc(.6,5.785),.6]]))[0]; p0[4]=60.5-q[0]; p0[5]=196.9-q[1]
        s=least_squares(R_,p0,bounds=(lo,hi),x_scale=[10,.2,.2,.05,10,10,.1,.1,.1,.1])
        if best is None or s.cost<best.cost: best=s
    p=best.x; R=R_(p)
    print(lab,'S %.2f pt/m  a %.1f  e %.1f  roll %.2f  Xf %.3f  Xr %.3f ztop %.3f  zsill %.3f'%(p[0],np.degrees(p[1]),np.degrees(p[2]),np.degrees(p[3]),p[6],p[6]+W,p[7],p[7]-H))
    n=np.cumsum([len(fwd),len(aft),len(top),len(win)])
    for nm,a,b in zip(('fwd','aft','top','win'),np.r_[0,n[:-1]],n): print('   ',nm,'rms pt %.2f max %.2f  (m %.3f)'%(np.sqrt((R[a:b]**2).mean()),R[a:b].max(),np.sqrt((R[a:b]**2).mean())/p[0]))
    return p
pa=run(aft,False,'outer line, 1.08x1.19:')
pb=run(aft_in,False,'inner line, 1.08x1.19:')
np.save('porte_p.npy',pb)

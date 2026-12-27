import numpy as np
def naca430(t,x,cl=.6):
    """epaisseur relative t, abscisses x (corde) ; ligne moyenne 30 (p=.15, m=.2025, k1=15.957 pour CL .3) mise a l'echelle ; renvoie xu,zu,xl,zl"""
    m,k1=.2025,15.957*cl/.3; x=np.asarray(x,float)
    zc=np.where(x<m,k1/6*(x**3-3*m*x**2+m*m*(3-m)*x),k1*m**3/6*(1-x)); dz=np.where(x<m,k1/6*(3*x**2-6*m*x+m*m*(3-m)),-k1*m**3/6)
    yt=5*t*(.2969*np.sqrt(x)-.1260*x-.3516*x**2+.2843*x**3-.1015*x**4); th=np.arctan(dz)
    return x-yt*np.sin(th),zc+yt*np.cos(th),x+yt*np.sin(th),zc-yt*np.cos(th),zc
if __name__=='__main__':
    x=np.r_[0,.5,.75,1.25,2.5,5,7.5,10,15,20,25,30,40,50,60,70,80,90,95,100]/100
    for t in (.16,.133):
        xu,zu,xl,zl,zc=naca430(t,x); print('NACA 430%.1f : cambrure max %.4f a x=%.3f, corde CL .6, z au BA slope'%(100*t,zc.max(),x[zc.argmax()]))
        for a in zip(100*x,100*xu,100*zu,100*xl,100*zl): print('  %6.2f  sup %7.3f %7.3f   inf %7.3f %7.3f'%a)
    X=np.linspace(0,1,2001); xu,zu,xl,zl,zc=naca430(.16,X); print('43016 zmax %.4f a %.3f ; zmin %.4f a %.3f ; cambrure max %.4f a %.3f'%(zu.max(),xu[zu.argmax()],zl.min(),xl[zl.argmin()],zc.max(),X[zc.argmax()]))
    xu,zu,xl,zl,zc=naca430(.133,X); print('43013.3 zmax %.4f a %.3f ; zmin %.4f a %.3f'%(zu.max(),xu[zu.argmax()],zl.min(),xl[zl.argmin()]))

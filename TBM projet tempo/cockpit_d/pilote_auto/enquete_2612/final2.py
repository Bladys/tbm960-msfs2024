"""tableau final : pire des cas (effet x0,5 / x1 / x1 avec equilibre decale / air agite) pour chaque vitesse"""
from rejeu import *
from marge_r import lim
for p,vr,ar in (((1.5,.2,1),6.,4.),((2,.2,1),6.,4.),((1.5,.2,1),10.,5.),((2,.2,1),10.,5.)):
    J=dict(r=p,vr=vr,ar=ar); print(p,vr,ar,'retard limite %.2f / %.2f'%(lim(J,1),lim(J,2)),end=' ')
    for v,z in ((120,3000),(230,10000),(200,28000)):
        B=[];C=[]
        for kt,b,rf in ((1,0,0),(.5,0,0),(1,1,0),(1,0,1)): B.append(lc(vol_l(J,v,z,'cap',130,besoin=.03*b,kt=kt,raf=2.*rf)[0])); C.append(lr(vol_l(J,v,z,'route',240,besoin=.03*b,kt=kt,raf=2.*rf)[0]))
        T=vol_l(J,v,z,'cap',130)[0]; print('| %d cap +%.1f route +%.2f/%.0fft taux %.1f acc %.1f'%(v,max(b[1] for b in B),max(c[1] for c in C),max(c[2] for c in C),abs(T[:,3]).max(),abs(np.diff(T[:,3])/h).max()),end=' ')
    print()

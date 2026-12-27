"""tableau final : pire des cas (effet x0,5 / x1 / x1 avec equilibre decale / air agite) pour chaque vitesse"""
from rejeu import *
N={'installe, lacet neutre':dict(p=(2,.5,4),r=(2,.5,1),vr=3.,ar=1.8),'HJet':JX['HJet'],'VisionJet':JX['VisionJet'],'CONSEILLE':dict(p=(2,.3,5),r=(1.5,.2,1),vr=5.,ar=3.),'secours calme':dict(p=(1.5,.2,4),r=(1.5,.1,1),vr=4.,ar=2.5),'secours vif':dict(p=(3,.5,8),r=(2,.2,1),vr=8.,ar=4.)}
for n,J in N.items():
    print('==',n,J)
    for v,z in CAS:
        A=[];B=[];C=[]
        for kt,b,rf in ((1,0,0),(.5,0,0),(1,1,0),(1,0,1)):
            A.append(mt(vol_t(J,v,z,'montee',110,I0=-2.5*b,kt=kt,raf=.4*rf)[0])); 
            B.append(lc(vol_l(J,v,z,'cap',130,besoin=.03*b,kt=kt,raf=2.*rf)[0])); C.append(lr(vol_l(J,v,z,'route',240,besoin=.03*b,kt=kt,raf=2.*rf)[0]))
        f=lambda L,i:max(x[i] for x in L)
        print('  %d kt %5d ft | montee %.0f a %.0f s, capture +%.0f ft, tenue %.0f ft, compens. %.1f | cap : depasse %.1f, reste %.1f | route : depasse %.2f NM, ecart 210-240 s %.0f ft'%(v,z,min(a[0] for a in A),f(A,0),f(A,1),f(A,2),f(A,3),f(B,1),f(B,3),f(C,1),f(C,2)))
print('lacet : conseille avec gain 1 en deg/s'); 
for y in (1.,9.7,57.3): print(y,' '.join('%d: %.0fs +%.2f/%.0fft'%(v,*lr(vol_l(N['CONSEILLE'],v,z,'route',240,yd=y)[0])) for v,z in CAS))

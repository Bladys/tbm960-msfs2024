from rejeu import *
def lim(J,kt):
    for r in (3,5,7,9,11,13,16,20):
        for v,z in ((120,3000),(230,10000),(200,28000)):
            R=vol_l(J,v,z,'cap',125,r=r,kt=kt,besoin=.03)[0]
            if len(R)<125/h-1 or np.ptp(R[-300:,3])>.6: return r*h
    return 9.
if __name__=="__main__":
  for p,vr,ar in (((2,.5,1),3,1.8),((1.5,.1,1),5,3),((1.5,.2,1),5,3),((2,.05,.4),10,5),((2,.2,1),5,3),((2,.5,1),5,3),((3,.5,1),6,3)): J=dict(r=p,vr=vr,ar=ar); print('roulis',p,vr,ar,'retard limite x1 %.2f s, x2 %.2f s'%(lim(J,1),lim(J,2)))

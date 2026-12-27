from gaine_fit import *
print("---- rayon 2,40 et angle 80 fixes, 28kemb prioritaire")
for a in (-74.75,-74.25,-73.75,-73.25,-72.75):
    f=lambda p: res(np.r_[p[0],p[1],a,math.radians(80),2.4],w28=6); s=least_squares(f,[4.3,-15.6]); q=np.r_[s.x,a,math.radians(80),2.4]; M=bouche(q)
    P=np.mean([CAMS[n][0](M) for n in ("j7","j9")],0); print("a",a,"x %.2f y %.2f"%tuple(s.x),"28kemb %.1f px"%proche(B[1:],pj28(M)).mean(),"centre z1 (%d,%d) au lieu de (450,235)"%tuple((P.min(0)+P.max(0))/2))
q=np.r_[c0,math.radians(80),2.4]; print("base : 28kemb %.1f px"%proche(B[1:],pj28(bouche(q))).mean())

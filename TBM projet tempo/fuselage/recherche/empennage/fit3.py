import numpy as np, importlib.util, io, contextlib
s=importlib.util.spec_from_file_location("fit","fit.py"); f=importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(f)
fit=f.fit; M=f.M
S=0.01296; TE=11.311
# centre line of the top view: fuselage sides
xs=[]
for y in range(395,500):
    r=np.nonzero(M[y,440:470])[0]+440; q=np.nonzero(M[y,555:575])[0]+555
    a=[v for v in r if v in (456,457)]; b=[v for v in q if v in (559,560,561)]
    if a and b: xs.append((np.mean(a)+np.mean(b))/2+.5)
print("centre from fuselage sides", np.mean(xs), len(xs))
C=(316.5+700.9)/2; print("centre from tailplane tips", C, "span", (700.9-316.0)*S)
C=508.5+0.5
def top(p): return (TE-(893.0-p[1])*S, (p[0]-C)*S)   # arm, y (+ = right side of picture = right wing)
def rep(name,p,q,tol=1.3):
    a,b,v,n,r=fit(p,q,tol); A=top(a);B=top(b)
    ang=np.degrees(np.arctan2(B[0]-A[0],B[1]-A[1]))
    print("%-34s n=%3d rms=%.2f  (arm %.3f, y %+.3f) -> (arm %.3f, y %+.3f)  slope %.2f deg"%(name,n,r,A[0],A[1],B[0],B[1],ang))
print("TOP VIEW")
rep("stab LE left",(331,799),(479,794)); rep("stab LE right",(536,794),(679,799))
rep("boot rear left",(324,805),(482,800)); rep("boot rear right",(534,800),(681,805))
rep("line1 left",(341,833),(495,838)); rep("line1 right",(524,838),(682,833))
rep("gap front left",(346,842),(502,850)); rep("gap front right",(515,850),(674,842))
rep("gap rear left",(332,844),(503,854)); rep("gap rear right",(515,854),(684,844))
rep("tab hinge left",(384,864),(485,870)); rep("tab hinge right",(531,870),(633,864))
rep("elev TE left",(320,862),(500,883)); rep("elev TE right",(517,883),(697,862))
rep("horn inner edge left",(332,806),(332,840)); rep("horn inner edge right",(683.5,806),(683.5,843))
rep("horn front left",(320,811),(332,811)); rep("horn front right",(684,811),(697,811))
rep("tab inner end right",(531,870),(531,881)); rep("tab outer end right",(635,864),(635,868)); rep("tab outer end left",(381,864),(381,868))
rep("fus side aft left",(478,703),(492,785)); rep("fus side aft right",(537,712),(523,792))
rep("fus side mid left",(459,550),(478,703),1.8); rep("fus side mid right",(557,560),(537,710),1.8)
rep("wing LE right",(573,354),(900,366)); rep("wing LE left",(60,366),(437,354))
rep("karman side left",(450,354),(449,455),1.6); rep("karman side right",(566,360),(568,470),1.6)
rep("karman aft taper left",(449,490),(456,519)); rep("karman aft taper right",(567,490),(560,519))
rep("wing TE left",(300,474),(445,488)); rep("wing TE right",(575,488),(720,474))
for y in (520,560,600,640,680,700,720,740,760,780,790,800,808,815,825,835,845,855,865,875,885,890):
    r=np.nonzero(M[y,440:580])[0]+440; print(y,"arm %.3f"%(TE-(893-y-.5)*S), [ "%+.3f"%((v+.5-C)*S) for v in r])

import sys; sys.path.insert(0,".")
import ortho as O, numpy as np
from scipy.interpolate import interp1d
f=lambda X:O.Pinv(X); X0=f([[0,0,0]])[0]; M=np.stack([f([e])[0]-X0 for e in np.eye(3)],1); inv=lambda p:np.linalg.solve(M,np.asarray(p,float)-X0)
vc=lambda y:(y-13.52)*25.547
px=9; u0=-215; v1=vc(4.6); o,U,V,N=O.repere("colonne")
P=dict(E=[(335,352),(430,362),(520,378),(600,402),(690,430),(740,452),(800,487),(860,527),(905,560)],B=[(334,352),(424,356),(524,364),(624,382),(724,410),(824,447),(919,497)],D=[(335,352),(430,355),(500,361),(600,384),(700,417),(800,459),(900,499),(945,514)])
def sur(k,n,n0=-1.5):
    c=inv(O.C[k][:3]); q=np.array(P[k],float); u=u0+q[:,0]/px; v=v1-q[:,1]/px; X=O.H_de("colonne",u,v,n0); d=X-c; t=((o-c)@N+n/25.4)/(d@N); Y=c+d*t[:,None]; return Y
for k in P: print(k,"oeil",inv(O.C[k][:3]).round(1))
for n in (-1.5,-6,-10,-14,-18,-22,-26,-30):
    Y={k:sur(k,n) for k in P}; g=np.arange(4.4,7.4,.5); L={k:interp1d(Y[k][:,0],Y[k][:,1],bounds_error=False,fill_value=np.nan)(g) for k in P}
    print("n %5.1f"%n," ".join("%s %s"%(k,np.round(L[k],2)) for k in P),"ecart E-B",np.nanmean(np.abs(L["E"]-L["B"])).round(3),"E-D",np.nanmean(np.abs(L["E"]-L["D"])).round(3),"B-D",np.nanmean(np.abs(L["B"]-L["D"])).round(3))

import numpy as np; z=np.load("refonte/retours_copie6/console/env.npz"); Q,K,N=z["Q"],z["K"],z["N"]; T=Q[[N[k].startswith("COCKPIT|COCKPIT_COQUE") for k in K]]
def h(u,n):
    a,b,c=T[:,0],T[:,1],T[:,2]; d=(b[:,0]-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(b[:,2]-a[:,2]); d=np.where(abs(d)<1e-9,1e-9,d); s=((u-a[:,0])*(c[:,2]-a[:,2])-(c[:,0]-a[:,0])*(n-a[:,2]))/d; t=((b[:,0]-a[:,0])*(n-a[:,2])-(u-a[:,0])*(b[:,2]-a[:,2]))/d; g=(s>=0)&(t>=0)&(s+t<=1); v=(a[:,1]+s*(b[:,1]-a[:,1])+t*(c[:,1]-a[:,1]))[g]; return v[v>-22].min() if (v>-22).any() else np.nan
us=[330,340,350,355,360,365,370,375,380,385,388,390,392]; print("n\\u",us)
for n in (-10,-30,-60,-100,-140,-180,-220,-240,-254): print(n,[round(float(h(u,n)),1) for u in us])

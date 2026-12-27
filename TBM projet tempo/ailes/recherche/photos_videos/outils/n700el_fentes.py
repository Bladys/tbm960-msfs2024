"""N700EL (TBM 700, 23 Jan 2019, right side, flaps at take-off) : width of the gap between the fixed and the moving half of the three flap fairings, slope of the lower edges
 scale : wheelbase 2.914 m = 1133.5 px on the centre line -> 389 px/m ; distance F/389 with F = 41.95 mm x 695 px/mm = 29155 px -> 74.9 m ; scale at Y : 389*74.9/(74.9-Y)"""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
B='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/'
I=np.asarray(Image.open(B+'TBM700_N700EL_2019-01-23_profil_droit_volets_decollage_4288.jpg').convert('RGB')).astype(float).mean(-1); I=gaussian_filter(I,.7)
ech=lambda y:389*74.9/(74.9-y)
def croise(v,x,lev,sens):
    for i in range(len(v)-1):
        if (v[i]-lev)*(v[i+1]-lev)<=0 and (v[i+1]-v[i])*sens>0: return x[i]+(lev-v[i])/(v[i+1]-v[i])*(x[i+1]-x[i])
def fente(nom,Y,xa,xg,xb,rows):
    """xa : on the aft half , xg : inside the gap , xb : on the forward half (image x grows toward the nose)"""
    out=[]
    for r in rows:
        x=np.arange(xa,xb+1); v=I[r-1:r+2,xa:xb+1].mean(0); g=xg-xa; k=max(0,g-8)+int(np.argmin(v[max(0,g-8):g+9])); m=v[k]; la=(np.median(v[:6])+m)/2; lb=(np.median(v[-6:])+m)/2
        ea=None
        for i in range(k,0,-1):
            if (v[i]-la)*(v[i-1]-la)<=0: ea=x[i]-(v[i]-la)/(v[i]-v[i-1]+1e-9); break
        eb=None
        for i in range(k,len(v)-1):
            if (v[i]-lb)*(v[i+1]-lb)<=0: eb=x[i]+(lb-v[i])/(v[i+1]-v[i]+1e-9); break
        out.append((r,ea,eb,None if ea is None or eb is None else eb-ea))
    print(nom,'scale %.0f px/m'%ech(Y)); [print('   row %d aft half edge %s fwd half edge %s gap %s px = %s mm'%(r,None if a is None else round(a,1),None if b is None else round(b,1),None if g is None else round(g,1),None if g is None else round(1000*g/ech(Y)))) for r,a,b,g in out]; return out
o=fente('OUTER',5.05,2396,2426,2452,range(2106,2140,4)); m=fente('MIDDLE',2.85,2292,2322,2350,range(2186,2224,4)); r=fente('ROOT',.81,2194,2228,2256,range(2262,2292,4))
def bas(nom,x0,x1,y0,y1,sens):
    X=[];Yy=[]
    for x in range(x0,x1,3):
        v=I[y0:y1,x-1:x+2].mean(1); g=np.gradient(v); k=int(np.argmax(g*sens)); 
        if 1<k<len(v)-2: d=(g[k-1]-g[k+1])/(2*(g[k-1]-2*g[k]+g[k+1])+1e-9); X.append(x); Yy.append(y0+k+np.clip(d,-1,1))
    X=np.array(X);Yy=np.array(Yy); ok=np.ones(len(X),bool)
    for _ in range(8): c=np.polyfit(X[ok],Yy[ok],1); e=Yy-np.polyval(c,X); s=max(e[ok].std(),.3); ok=abs(e)<2.5*s
    print('%-26s slope %.1f deg (goes down toward the tail) , rms %.2f px on %d points, y at %d = %.1f'%(nom,np.degrees(np.arctan(-c[0])),e[ok].std(),ok.sum(),x0,np.polyval(c,x0)))
bas('outer aft half lower edge',2325,2412,2130,2170,-1); bas('middle aft half lower edge',2195,2305,2215,2260,-1); bas('root aft half lower edge',2100,2210,2280,2325,1); bas('root fwd half lower edge',2245,2330,2268,2300,1)

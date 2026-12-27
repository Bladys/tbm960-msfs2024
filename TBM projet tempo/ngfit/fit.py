import numpy as np
# coordinates in units of tyre diameter D, origin = front lower corner of the RIGHT door, x forward, y down (image, camera ~abeam right side)
# TBM 850 N851TB, video W8sqaZ-EyUo
T=[898.55,898.70,898.80,899.40,900.0,900.6,901.2,901.8,902.4,903.0,903.25,903.4]
tyre={898.55:(-2.488,.284),898.70:(-2.498,.284),898.80:(-2.482,.290),899.40:(-2.323,.633),900.0:(-2.060,.985),900.6:(-1.748,1.268),901.2:(-1.476,1.470),901.8:(-1.173,1.597),902.4:(-.855,1.674),903.0:(-.516,1.675),903.25:(-.360,1.660),903.4:(-.303,1.655)}
ltl={898.55:(-1.836,.135),898.70:(-1.851,.135),898.80:(-1.837,.141),899.40:(-1.691,.379),900.0:(-1.502,.622),900.6:(-1.268,.807),901.2:(-1.070,.939),901.8:(-.845,1.018),902.4:(-.616,1.067),903.0:(-.368,1.049),903.25:(-.257,1.026),903.4:(-.195,1.022)}
utl={900.0:(-1.094,.098),900.6:(-.962,.211),901.2:(-.852,.301),901.8:(-.726,.349),902.4:(-.594,.380),903.0:(-.453,.359),903.25:(-.426,.356),903.4:(-.354,.354)}
aft={901.8:(-1.217,.173),902.4:(-1.116,.286),903.0:(-.982,.350),903.25:(-.915,.378),903.4:(-.898,.398)}
# pivot-line angle (deg, + = lower end aft)
def ang(a,b): # from b (upper) to a (lower)
    dx=a[0]-b[0]; dy=a[1]-b[1]
    return np.degrees(np.arctan2(-dx,dy))
print("t   pivotline  LTL->tyre")
th={}
diffs=[]
for t in T:
    v=ang(tyre[t],ltl[t])
    if t in utl:
        p=ang(ltl[t],utl[t]); diffs.append(v-p); print(t,round(p,1),round(v,1),round(v-p,1))
    else: print(t,'-',round(v,1))
off=np.mean(diffs); print("mean diff",off,np.std(diffs))
for t in T:
    v=ang(tyre[t],ltl[t])-off
    th[t]= (v+ang(ltl[t],utl[t]))/2 if t in utl else v
print({k:round(v,1) for k,v in th.items()})
def R(a):
    a=np.radians(a)
    # rotate body vector (x fwd, y down) defined at angle 0 -> lower end goes aft (-x) for + angle
    return np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
def fit(sets,drift=False,ts=None):
    rows=[];rhs=[]
    n=2+(1 if drift else 0)+2*len(sets)
    for i,s in enumerate(sets):
        for t,p in s.items():
            if ts and t not in ts: continue
            r=R(th[t])
            for k in range(2):
                row=np.zeros(n); row[k]=1
                if drift and k==0: row[2]=(t-901)
                j=2+(1 if drift else 0)+2*i
                row[j]=r[k,0]; row[j+1]=r[k,1]
                rows.append(row); rhs.append(p[k])
    A=np.array(rows);b=np.array(rhs)
    x,res,rk,sv=np.linalg.lstsq(A,b,rcond=None)
    e=A@x-b
    return x,np.sqrt(np.mean(e**2)),np.abs(e).max()
for drift in (False,True):
    x,rms,mx=fit([tyre,ltl,utl,aft],drift)
    k=2+(1 if drift else 0)
    print("drift",drift,"pivot O (D):",x[:2].round(3),"drift/s",x[2].round(3) if drift else None,"rms",round(rms,4),"max",round(mx,4))
    for name,i in (("tyre",0),("ltl",1),("utl",2),("aft",3)):
        v=x[k+2*i:k+2*i+2]; print("  ",name,"body vec at pivot-line-vertical:",v.round(3),"radius",round(float(np.hypot(*v)),3))

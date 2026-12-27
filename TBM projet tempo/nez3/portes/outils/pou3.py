from tri import *
from scipy.optimize import least_squares
a,u=PC.charniere(1); z865d=zz(R5,230,1900/1152)
T={'906':[z906((690,275),(993,243),(840,238),(850,286)),z906((1315,152),(1672,105),(1490,106),(1500,158))],
   '873':[z873((700,347),(1027,343),(862,333),(865,358)),z873((1325,283),(1700,270),(1510,260),(1515,297))],
   '874':[z874((615,385),(925,370),(770,360),(775,396)),z874((1190,292),(1540,268),(1360,266),(1365,304))],
   '865':[z865((553,90),(770,103),(660,86),(665,106)),z865((1010,92),(1255,104),(1130,87),(1135,108)),z865d((905,135),(1068,143),(985,131),(985,148)),z865d((1322,137),(1492,146),(1405,134),(1405,151))]}
t=np.linspace(0,2*np.pi,181)
def cercle(D,x0,y50,s0,phi=0.0):
    x=x0+D/2*np.cos(t)*math.cos(phi); s=s0+D/2*np.sin(t); return np.stack([x,y50+(s-50)*.0769+D/2*np.cos(t)*math.sin(phi),A_S-s],1)
ims=list(T)
def res(p,detail=False):
    D,y50,x0=p[:3]; ss=p[3:7]; sh=p[7:].reshape(-1,2); r=[]
    for i,im in enumerate(ims):
        for k,P in enumerate(T[im]):
            q=proj(im,cercle(D,x0,y50,ss[k]))[:,:2]+sh[i]
            P=np.array(P); r+= [P[0][0]-q[:,0].min(), P[1][0]-q[:,0].max()]
            # ecart vertical au milieu
            for j in (2,3):
                c=q[np.abs(q[:,0]-P[j][0])<4]; v=c[:,1].min() if j==2 else c[:,1].max(); r.append(P[j][1]-v)
    r=np.array(r); 
    return r if detail else np.r_[r, sh.ravel()/3.0, x0/.05]
p0=np.r_[3.0,14.45,0,43.5,50.2,57.0,63.8,np.zeros(8)]
o=least_squares(res,p0); print('D %.2f y(50) %.2f x0 %.2f centres s %s'%(o.x[0],o.x[1],o.x[2],np.round(o.x[3:7],2)),'decalages',np.round(o.x[7:].reshape(-1,2),1).tolist(),'residu px',round(float(np.sqrt((res(o.x,True)**2).mean())),2)); print('dessus peau a s=50',np.interp(0,PC.demi(50.)[:19,0],PC.demi(50.)[:19,1]))

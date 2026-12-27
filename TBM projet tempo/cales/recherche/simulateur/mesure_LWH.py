import numpy as np
from scipy.optimize import least_squares
# sommets lus (px de la vignette 168x168) ; ordre: avant pres apex, avant pres bas-av, avant pres bas-ar, avant loin apex, avant loin bas-av, arriere idem
P={
'02_L250_W270_H85':(250,270,85,[(78.6,91.5),(68.0,115.3),(87.0,104.5),(29.8,67.6),(21.4,87.6),(141.6,63.7),(132.1,85.5),(148.0,77.9),(96.2,42.3),(87.6,61.2)]),
'02_L300_W570_H120':(300,570,120,[(87.5,103.7),(78.2,124.2),(96.0,115.5),(29.1,69.8),(21.9,87.3),(140.5,80.1),(131.6,99.1),(146.6,92.3),(80.9,52.3),(73.4,68.4)]),
'02_L440_W400_H120':(440,400,120,[(72.6,100.5),(63.8,120.8),(80.1,111.6),(30.9,79.1),(24.1,97.3),(138.7,73.0),(130.7,90.5),(145.0,83.6),(100.1,53.7),(93.0,70.5)]),
'02_L520_W370_H120':(520,370,120,[(68.5,100.3),(60.7,119.8),(75.7,111.0),(31.6,81.2),(24.4,98.0),(136.6,72.6),(129.1,88.0),(141.0,82.3),(101.2,56.2),(95.4,70.3)]),
}
names=list(P)
def pts(W,D,H,b):
    q=[]
    for s in (-1,1):
        y0=s*D/2
        q+= [(W/2,y0,H),(W/2,y0-b/2,0),(W/2,y0+b/2,0),(-W/2,y0,H),(-W/2,y0-b/2,0)]
    return np.array(q,float)
def proj(X,yaw,pitch,f,t):
    cy,sy=np.cos(yaw),np.sin(yaw); cp,sp=np.cos(pitch),np.sin(pitch)
    # camera regardant vers le bas : axes droite, haut, profondeur
    r=np.array([cy,sy,0.]); d=np.array([-sy*cp,cy*cp,-sp]); u=np.cross(r,d)
    Y=np.stack([X@r,X@u,X@d],1)+t
    return np.stack([84+f*Y[:,0]/Y[:,2],84-f*Y[:,1]/Y[:,2]],1)
def unpack(v,persp=True):
    yaw,pitch,f,r=v[:4]; return yaw,pitch,f,r,[v[4+5*i:9+5*i] for i in range(4)]
def res(v):
    yaw,pitch,f,r,q=unpack(v); o=[]
    for n,(tx,ty,tz,D,W) in zip(names,q):
        L,W0,H,obs=P[n]; o.append((proj(pts(W*100,D*100,H,r*H),yaw,pitch,f*100,np.array([tx*100,ty*100,tz*1000]))-np.array(obs)).ravel())
    return np.concatenate(o)
best=None
for yaw in np.radians([-60,-40,-20,20,40,60]):
  for pitch in np.radians([20,35,50]):
    for f in (2.,5.):
      v0=[yaw,pitch,f,1.1]+sum([[0,0,f*2.2,(P[n][0]+100)/100,P[n][1]/100] for n in names],[])
      try: s=least_squares(res,v0,x_scale='jac',max_nfev=400)
      except Exception as e: continue
      if best is None or s.cost<best.cost: best=s
s=best; yaw,pitch,f,r,q=unpack(s.x)
print('rms px',np.sqrt(np.mean(s.fun**2)),'max',np.abs(s.fun).max(),'yaw',np.degrees(yaw),'pitch',np.degrees(pitch),'f',f*100,'base/H',r)
J=s.jac; cov=np.linalg.pinv(J.T@J)*(s.fun@s.fun)/(len(s.fun)-len(s.x)); sd=np.sqrt(np.diag(cov))
print('sd base/H',sd[3],'sd f',sd[2]*100)
for i,(n,(tx,ty,tz,D,W)) in enumerate(zip(names,q)):
    L,W0,H,_=P[n]; b=r*H
    print(n,'entraxe %.0f +-%.0f'%(D*100,sd[4+5*i+3]*100),'| jour interieur a la base %.0f'%(D*100-b),'| hors tout %.0f'%(D*100+b),'| nom L',L,'| longueur %.0f +-%.0f'%(W*100,sd[4+5*i+4]*100),'nom W',W0)

# how many screws round the oval/round access panel of the lower wing skin (TBM 850 C-GOWX, salvage report p.4) ? projective fit of n equal steps on a circle
import numpy as np
P=np.array([(1062,1),(993,15),(934,39),(893,62),(876,83),(876,99),(894,111),(925,119),(967,122),(1014,120),(1069,114),(1124,103),(1177,88),(1224,70),(1258,50),(1280,28),(1279,6)],float)
E=np.array([(1010,0),(960,18),(930,33),(900,50),(870,71),(855,88),(854,100),(870,115),(900,124),(940,127.5),(980,127.5),(1030,123),(1080,116),(1130,105.5),(1180,92),(1230,75),(1270,57),(1295,39),(1310,20),(1315,3)],float)
def H(s,d):
    A=[]; ms,md=s.mean(0),d.mean(0); ks,kd=s.std(),d.std(); s2,d2=(s-ms)/ks,(d-md)/kd
    for (x,y),(u,v) in zip(s2,d2): A+=[[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    h=np.linalg.svd(np.array(A))[2][-1].reshape(3,3); T1=np.array([[1/ks,0,-ms[0]/ks],[0,1/ks,-ms[1]/ks],[0,0,1]]); T2=np.array([[kd,0,md[0]],[0,kd,md[1]],[0,0,1]]); return T2@h@T1
def ap(M,p): q=np.c_[p,np.ones(len(p))]@M.T; return q[:,:2]/q[:,2:]
for n in range(18,34):
    t=2*np.pi*np.arange(len(P))/n; s=np.c_[np.cos(t),np.sin(t)]; M=H(s,P); r=np.hypot(*(ap(M,s)-P).T); q=ap(np.linalg.inv(M),E); rad=np.hypot(*q.T); print(n,'rms %.2f px max %.2f'%(np.sqrt((r**2).mean()),r.max()),' panel edge radius / screw circle radius %.3f +- %.3f'%(rad.mean(),rad.std()))
print('--- n = 20 : head diameter in units of the panel diameter')
n=20; t=2*np.pi*np.arange(len(P))/n; s=np.c_[np.cos(t),np.sin(t)]; M=np.linalg.inv(H(s,P)); R=1.111
for a,b in (((977.5,20.5),(1014,9.5)),((918.5,44),(950.5,34.5)),((880.5,65.5),(907.5,57.5)),((863,85),(889.5,80)),((1244,54),(1275,46)),((1213,74.5),(1238,66.5)),((1265,33),(1298,24))):
    q=ap(M,np.array([a,b],float)); print(' head width / panel diameter %.4f'%(np.hypot(*(q[1]-q[0]))/(2*R)))

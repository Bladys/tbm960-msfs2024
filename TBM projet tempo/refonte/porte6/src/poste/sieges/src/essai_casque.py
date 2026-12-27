import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import apercu as A, construire as K, numpy as np, pose_masque as PM
K.finitions(); C=K.casque(); N=K.siege()+K.masques()+C
print("casque",sum(K.tris(n) for n in C)); V=np.vstack([l["v"] for l in C[0].lots]); H=V/25.4+np.array([12.3,0,-140]); print("H",H.min(0).round(2),H.max(0).round(2))
g=PM.garniture(); pire=[]
vs=np.linspace(-330,90,421)
for a in np.linspace(-151.5,-141,8):
    P,n=g(np.full(421,(PM.A0-a)*25.4),vs,np.zeros(421)); k=np.abs(H[:,2]-a)<.8; q=H[k]
    if len(q): xw=np.interp(q[:,1],P[:,1],P[:,0]); pire.append((round(float(a),2),round(float(((xw-q[:,0])*25.4).min()),1)))
print("ecart a la paroi (mm) par tranche",pire)
W=np.vstack([l["v"] for n in K.masques() for l in n.lots]); D=[np.linalg.norm(W-v,axis=1).min() for v in V[::3]]; print("plus proche du masque %.1f mm"%min(D))
T=np.vstack([l["v"] for n in K.siege() for l in n.lots]); D=[np.linalg.norm(T-v,axis=1).min() for v in V[::3]]; print("plus proche du siege %.1f mm"%min(D))
e=lambda x,y,z:tuple((np.array((x,y,z))-np.array([12.3,0,-140]))*25.4)
A.planche(N,[(e(4,25.5,-150),e(19,27.0,-153.5),1.75),(e(-11.4,25.2,-135),e(18.5,23,-148),2.6),(e(8,24,-128),e(19,23,-146.5),2.0)],"ap_casque.jpg",L=690,H=760)

from ang import *
Z=np.load(W+"/nez3/portes/outils/tir_droite.npy"); X0,X1=Z; u=(X1-X0)/np.linalg.norm(X1-X0)
def sur_axe(im,p):
    """abscisse le long de l'axe (pouces depuis y=11.5) du point de l'axe le plus proche du pixel"""
    t=np.linspace(-3,30,3301); q=proj(im,X0+t[:,None]*u)[:,:2]; i=int(np.argmin(np.linalg.norm(q-np.array(p),axis=1))); X=X0+t[i]*u; z=proj(im,X)[0,2]; return t[i],X,C9[im]['f']/z*1.0
for im,n,p in [('874','joint',(978,195)),('874','bout alu',(1010,400)),('865','joint',(R5+712,107)),('865','bout alu',(R5+713,576)),('873','joint',(813,195)),('873','bout alu',(843,496)),('876','joint',(940,152)),('876','bout alu',(966,345)),('877','bout alu',(850,100)),('854','joint',(684,85)),('854','bout alu',(710,238))]:
    t,X,k=sur_axe(im,p); print(im,n,'t %.2f'%t,np.round(X,2),'px/in %.1f'%k)
M=np.load(W+"/nez3/portes/outils/tir_bords.npy",allow_pickle=True).item()
for im,B in M.items():
    w=B[:,2]-B[:,1]; k=[sur_axe(im,B[i,3:5]) for i in (5,20,40,55)]; print(im,'diametre (in) le long :',[ '%.1f: %.2f'%(a[0],np.median(w[max(0,i-5):i+5])/a[2]) for a,i in zip(k,(5,20,40,55))])
# rencontre avec la porte ouverte
for deg in (86,87.5):
    t=np.linspace(15,30,151); P=X0+t[:,None]*u; Q=PC.tourne_porte(P,1,-deg)
    for i in range(0,151,10):
        s=A_S-Q[i,2]; d=PC.demi(s); L=np.linalg.norm(d-Q[i,:2],axis=1).min(); k=int(np.argmin(np.linalg.norm(d-Q[i,:2],axis=1))); print(deg,'t %.1f'%t[i],'ferme',np.round(Q[i],2),'s %.2f'%s,'dist peau ~%.2f'%L, 'y %.2f yd %.2f'%(Q[i,1],PC.yd(s))) if L<4 else None

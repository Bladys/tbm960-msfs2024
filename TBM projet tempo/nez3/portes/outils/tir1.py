from ang import *
# axe du tube du tirant deploye : deux points par image (milieu du tube), pixels de l'image d'origine
A={'874':[(942.5,0.0),(1005.0,330.0)],'873':[(790.5,0.0),(838.0,440.0)],'876':[(912.0,0.0),(960.0,290.0)],'877':[(839.0,0.0),(853.0,90.0)],'854':[(658.0,0.0),(705.0,205.0)],'865':[(R5+711.0,0.0),(R5+712.5,530.0)]}
def bords(im,p,q,n=60,port=30):
    """milieu et largeur du tube le long de l'axe approche, par les deux plus forts gradients"""
    I=np.asarray(Image.open(W+"/compartiment/video/%s.jpg"%('865d' if im=='865' else im)).convert("L"),float); I=gaussian_filter(I,.7); d0=R5 if im=='865' else 0
    p,q=np.array(p)-[d0,0],np.array(q)-[d0,0]; t=(q-p)/np.linalg.norm(q-p); N=np.array([-t[1],t[0]]); r=np.arange(-port,port+.25,.25); out=[]
    for k in np.linspace(.04,.96,n):
        P=p+(q-p)*k+N*r[:,None]; v=map_coordinates(I,[P[:,1],P[:,0]],order=1,mode='nearest'); g=np.gradient(v,.25); m=np.abs(r)<14; a=np.where(m&(r<0),0,0); 
        # bord montant et descendant de part et d'autre du centre
        L=np.where((r<0)&(r>-14),np.abs(g),0); R=np.where((r>0)&(r<14),np.abs(g),0); i,j=int(np.argmax(L)),int(np.argmax(R)); out.append((k,r[i],r[j],*(p+(q-p)*k+N*(r[i]+r[j])/2+[d0,0])))
    return np.array(out)
M={}
for im,(p,q) in A.items():
    B=bords(im,p,q); w=B[:,2]-B[:,1]; print(im,'largeur px : 1re moitie %.1f, 2e moitie %.1f'%(np.median(w[:30]),np.median(w[30:])),'decalage du milieu',np.round(np.median(B[:30,1]+B[:30,2])/2,1),np.round(np.median(B[30:,1]+B[30:,2])/2,1)); M[im]=B
np.save(W+"/nez3/portes/outils/tir_bords.npy",M,allow_pickle=True)
# droite 3D : point G et direction, au mieux sur tous les milieux
obs=[(im,B[i,3:5]) for im,B in M.items() for i in range(0,len(B),3)]
def droite3(p):
    return np.array([p[0],p[1],p[2]]),np.array([p[3],p[4],p[5]])
def res(p,sh=None):
    X0,X1=np.array(p[:3]),np.array(p[3:6]); r=[]
    for im in M:
        q=proj(im,np.stack([X0,X1]))[:,:2]; t=(q[1]-q[0])/np.linalg.norm(q[1]-q[0]); n=np.array([-t[1],t[0]]); P=M[im][::3,3:5]; r+=list(((P-q[0])@n))
    return np.array(r+[(p[1]-12)*50,(p[4]-32)*50])
o=least_squares(res,[20.6,12,-68,14,32,-64]); X0,X1=o.x[:3],o.x[3:6]; u=(X1-X0)/np.linalg.norm(X1-X0); r=res(o.x)[:-2].reshape(len(M),-1); print('droite',np.round(X0,2),np.round(X1,2),'dir',np.round(u,3),{im:np.round(np.abs(x).mean(),1) for im,x in zip(M,r)})
np.save(W+"/nez3/portes/outils/tir_droite.npy",np.stack([X0,X1]))
# point le plus proche de F et passage pres de la porte ouverte
F=np.array(formes.ps(20.62,11.45,64.42)); print('distance du pied F a la droite',round(float(np.linalg.norm(np.cross(F-X0,u))),2),'point le plus proche',np.round(X0+u*((F-X0)@u),2),'F',np.round(F,2))

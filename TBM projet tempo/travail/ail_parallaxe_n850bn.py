# controle independant de la fente avant inferieure de l'aileron : N850BN (autre angle de vue), meme modele affine + relief
import numpy as np
src=np.array([[3073.5,545.5],[3333,686],[3106,842]],float); dst=np.array([[239.5,-133.9],[239.5,-178.4],[200.8,-182.0]],float)
rng=np.random.default_rng(0)
def f(src,g):
    A=np.linalg.solve(np.c_[src,np.ones(3)],dst); M=np.linalg.inv(A[:2].T); U,s,Vt=np.linalg.svd(M)
    th=np.arccos(s[1]/s[0]); d=Vt[1]*np.tan(th); out=[]
    for (p,xv) in g:
        x,a=np.array([p[0],p[1],1.0])@A; h=(x-xv)/d[0]; out.append((x,a,h*25.4,a-h*d[1]))
    return np.degrees(th),d,s,np.array(out)
G=[((3231,645),239.5),((2993,795),200.8)]
th,d,s,o=f(src,G); print("inclinaison %.1f deg, vecteur relief->(x,a) %s, px/pouce %s"%(th,np.round(d,3),np.round(s,2)))
S=[f(src+rng.normal(0,1.5,src.shape),[((p[0]+rng.normal(0,1.5),p[1]+rng.normal(0,1.5)),x) for p,x in G])[3] for _ in range(400)]; S=np.array(S)
for i,n in enumerate(("ext.","int.")):
    print("fente %s : lu x %.1f a %.2f ; relief %.0f +-%.0f mm ; a corrige %.2f +-%.2f in"%(n,o[i,0],o[i,1],o[i,2],S[:,i,2].std(),o[i,3],S[:,i,3].std()))
# meme incertitude pour RIAT
srcR=np.array([[100,287],[1000,208],[1318,672]],float); GR=[((670,262),239.5),((945,735),200.8)]
thR,dR,sR,oR=f(srcR,GR); SR=np.array([f(srcR+rng.normal(0,3,srcR.shape),[((p[0]+rng.normal(0,3),p[1]+rng.normal(0,3)),x) for p,x in GR])[3] for _ in range(400)])
for i,n in enumerate(("ext.","int.")): print("RIAT fente %s : a corrige %.2f +-%.2f in ; relief %.0f +-%.0f mm"%(n,oR[i,3],SR[:,i,3].std(),oR[i,2],SR[:,i,2].std()))
# joint du carenage de volet externe : bords, sur N850BN, au droit de la fente avant (relief inconnu, donne la valeur lue)
A=np.linalg.solve(np.c_[src,np.ones(3)],dst)
for n,p in (("bord ext. du carenage, avant",(3000,800)),("bord int. du carenage, avant",(2985,815)),("carenage pointe avant",(2955,786)),("carenage bout arriere ext.",(3118,866)),("carenage bout arriere int.",(3104,893)),("coin BF aileron int",(3106,842))):
    x,a=np.array([p[0],p[1],1.0])@A; print("%-32s lu |x| %.3f m a %.1f in"%(n,x*0.0254,a))

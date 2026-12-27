np.set_printoptions(precision=2,suppress=True,linewidth=200)
print("T_B",P.T_B,"N_B",P.N_B,"L",P.L_BANDE)
for a in (-198,-199.5,-201,-207.7,-221.7,-232.8): q=P.b0(a)[0]; print(a,q,q+P.L_BANDE*P.T_B,"s1",P.S1Y(a),"plan x=19.2:",q+(19.2-q[0])/P.T_B[0]*P.T_B)
P._CYL[:]=P._logements(); P._BOUR[:]=[P._bourrelet()]
import itertools
from PIL import Image
X=np.arange(17.5,25.2,.02); Y=np.arange(-18,-8,.02); G=np.stack(np.meshgrid(X,Y),-1).reshape(-1,2); I=[]
for a in (-198.5,-199.3,-199.45,-199.6,-199.8,-200.1,-200.6,-202,-210,-216):
    q=np.c_[G,np.full(len(G),a)]; c=P.champ_caisson(q).reshape(len(Y),-1); k=P.champ_poutre(q).reshape(len(Y),-1); im=np.full((*c.shape,3),255,np.uint8); im[k<0]=(70,70,70); im[c<0]=(220,190,140); im[(c<0)&(k<0)]=(200,90,60); I.append(im[::-1])
W=np.vstack([np.hstack(I[:5]),np.hstack(I[5:])]); Image.fromarray(W).save("img/sec_av.png")
Z=np.arange(-203,-197,.02); I=[]
for y in (-11,-12,-12.8,-13.3,-13.8,-14.3,-14.8,-15.3):
    G=np.stack(np.meshgrid(X,Z),-1).reshape(-1,2); q=np.c_[G[:,0],np.full(len(G),y),G[:,1]]; c=P.champ_caisson(q).reshape(len(Z),-1); k=P.champ_poutre(q).reshape(len(Z),-1); im=np.full((*c.shape,3),255,np.uint8); im[k<0]=(70,70,70); im[c<0]=(220,190,140); im[(c<0)&(k<0)]=(200,90,60); im[0]=0;im[:,0]=0; I.append(im)
W=np.vstack([np.hstack(I[:4]),np.hstack(I[4:])]); Image.fromarray(W).save("img/sec_av_h.png")
print("X_ESC",[(y,round(float(P.X_ESC(y,-210)),2)) for y in (-16,-14,-8,0,5,8)])
print("AF_TAB",P.AF_TAB)

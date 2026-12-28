# mesure, en mm, le bord du joint noir de la glace : vrai (photo) et notre (rendu meme angle), perpendiculairement au contour de notre glace ; puis camera affinee pour juger la FORME
import os, sys; Q=int(os.environ["Q"]); sys.argv=["x","coind"]; src=open("refonte/retours_copie8/porte/apercu_n.py",encoding="utf8").read().split('if v=="photo"')[0]; exec(src)
sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; import peau as K; from scipy.ndimage import map_coordinates, gaussian_filter; from scipy.optimize import least_squares
def pr(w,X): c=(X-w[3:6])@rot(w[:3]).T; return np.stack([w[6]*c[:,0]/c[:,2]+w[7],w[6]*c[:,1]/c[:,2]+w[8]],1)
nom,f,cal,w0=(("p14","refonte/retours_copie8/photos/p14.jpg","cale3_0",1171),("n964","refonte/porte6/refs/04_n964bl_face_interieure_entiere.jpg","cale964_0",1440),("fh","refonte/porte6/refs/01_fhahf_porte_ouverte_tranche_cadre.jpg","calefh_0",1449))[Q]
c_=K.verre("vitre_porte"); L_=c_.longueur_mm if not callable(c_.longueur_mm) else c_.longueur_mm(); l=np.arange(0,L_,12.); q=c_.a(l); n=c_.normale(l); X0=K.exterieur(q,12.); X1=K.exterieur(q+n*(10/25.4),12.); w=np.load(D+cal+".npy")
I=Image.open(f).convert("RGB"); k=I.width/w0; Ph=gaussian_filter(np.asarray(I.convert("L")).astype(float),k*.5); H0=I.height/k
a0,b0=pr(w,X0).min(0)-40,pr(w,X0).max(0)+40; Bx=(max(int(a0[0]),0),max(int(a0[1]),0),min(int(b0[0]),w0),min(int(b0[1]),int(H0))); E=2.0; R_=np.asarray(rend(rot(w[:3]),w[3:6],w[6],w[7],w[8],Bx,E).convert("L")).astype(float)
S=np.arange(-34,34.1,.25)                                                          # mm le long de la normale, + = cote garniture
def prof(A,w,ox,oy,e,sh=0): u0,u1=pr(w,X0),pr(w,X1); d=(u1-u0)/10; Y=u0[:,None]+d[:,None]*(S[None,:,None]+sh); return map_coordinates(A,[(Y[...,1]-oy)*e,(Y[...,0]-ox)*e],order=1,mode="constant",cval=-1),np.linalg.norm(d,axis=1)
def bande(p):
    if p.min()<0: return np.nan,np.nan,0
    m=abs(S)<=20; i=np.flatnonzero(m)[np.argmin(p[m])]; v=p[i]; j=i
    ext=np.median(p[min(i+24,len(S)-1):min(i+80,len(S))]) if i+30<len(S) else np.nan; inn=np.median(p[max(i-80,0):max(i-24,1)])
    if not (ext-v>25 and inn-v>25): return np.nan,np.nan,0
    t=v+.5*(ext-v)
    while j<len(S)-1 and p[j]<t: j+=1
    t2=v+.5*(inn-v); g=i
    while g>0 and p[g]<t2: g-=1
    return S[g],S[j],ext-v
A,mm=prof(Ph,w,0,0,k); Bn,_=prof(R_,w,Bx[0],Bx[1],E); va=np.array([bande(p) for p in A]); vb=np.array([bande(p) for p in Bn]); ok=~np.isnan(va[:,0])&~np.isnan(vb[:,0])&(va[:,1]-va[:,0]<26); P3=X0
print(nom,"stations",len(l),"lues",ok.sum(),"px/mm median %.2f"%np.median(mm[ok]))
for i in np.flatnonzero(ok)[::max(1,ok.sum()//14)]: print("  l %4.0f (y %.1f a %.1f) vrai joint %5.1f a %5.1f = %4.1f mm | notre %5.1f a %5.1f = %4.1f mm"%(l[i],P3[i,1],P3[i,2],va[i,0],va[i,1],va[i,1]-va[i,0],vb[i,0],vb[i,1],vb[i,1]-vb[i,0]))
la,lb=va[ok,1]-va[ok,0],vb[ok,1]-vb[ok,0]; print("  largeur mediane : vrai %.1f mm, notre %.1f mm"%(np.median(la),np.median(lb))); e=va[ok,1]-vb[ok,1]; print("  bord cote garniture, vrai - notre : mediane %.1f, 10-90 %% %.1f a %.1f"%(np.median(e),*np.percentile(e,[10,90])))
np.savez(D+"fen3_%s.npz"%nom,l=l,ok=ok,va=va,vb=vb,w=w)

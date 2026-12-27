import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cab_faux; from cab_faux import T
import numpy as np, json, peau as K, pieces6_cabine as C
u=lambda L:sum((m for m,f in L),0); g=lambda L,f_:sum((m for m,f in L if f==f_),0)
hg,hd=C.geo_haut(1)[0][0],C.geo_haut(-1)[0][0]; pl=C.geo_plafond()[0][0]; iss=C.geo_issue()[0][0]; cu=C.geo_issue_cuir("c")[0][0]
def po(n): e,t=K.decoupe(n); return K.panneau(e,t,bord_mm=1.5,retombee_mm=7,garde_mm=0,n_arc=1,pas_mm=22,maille_mm=(46,95))
def j(n,A,B,c):
    try: r=K.controle_joint(A,B,c); print(n,*[(k,"min %.2f med %.2f max %.2f"%(np.nanmin(r[k]),np.nanmedian(r[k]),np.nanmax(r[k])),"mesures",int(np.isfinite(r[k]).sum()),"/",len(r[k])) for k in ("jeu","marche")]); h=np.abs(r["jeu"]-np.nanmedian(r["jeu"]))>.5; print("     hors +-0,5 :",int(h.sum()),r["q"][h].round(1).tolist()[:6])
    except Exception as e: print(n,"ERR",repr(e)[:200])
j("issue / garniture fixe",iss,hd,"issue"); j("montant g",po("poste_haut_g"),hg,"montant_arriere_g"); j("montant d",po("poste_haut_d"),hd,"montant_arriere_d"); j("plafond g",pl,hg,"plafond_g"); j("plafond d",pl,hd,"plafond_d"); j("joint plafond",po("plafond_poste"),pl,"joint_plafond")
# corde : milieux des aretes et centres des faces contre S, sur les faces plates
for n,m in (("haut g",hg),("haut d",hd),("plafond",pl),("issue",iss)):
    m=m.garde("face"); t=m.triangles(); P=m.V[t]; X=np.concatenate([(P[:,i]+P[:,(i+1)%3])/2 for i in range(3)]+[P.mean(1)]); e=np.abs(K.vers_carte(X)[1]); G=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(G,axis=1); d=(G/A[:,None]*C._u(m.N[t].mean(1))).sum(1)
    print("corde",n,"max %.3f mm, 99%% %.3f"%(e.max(),np.percentile(e,99)),"facette/normale 99.9%% %.1f deg"%np.degrees(np.arccos(np.clip(np.percentile(d,.1),-1,1))),"faces retournees",int((d<0).sum()),"part de surface",round(float(A[d<0].sum()/A.sum()),6))
# densite d'UV
for n,m in (("haut g",hg),("haut d",hd),("plafond",pl),("issue",iss),("ebrasement F2",g(C.geo_hublot("F2"),C.CREME))): print("densite UV",n,np.round(K.densite(m),3))
for h in C.HUBLOTS: b=g(C.geo_hublot(h),C.CREME); e=K.vers_carte(b.V)[1]; v=K.vers_carte(C.geo_vitre(h)[0][0].V)[1]; print(h,"ebrasement e %.1f..%.1f  vitre %.1f..%.1f"%(e.min(),e.max(),v.min(),v.max()))

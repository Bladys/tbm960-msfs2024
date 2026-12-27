import sansbl, sys, numpy as np, math
import pieces_fus_porte_pilote as M
K,F,MV=M.K,M.F,M.MV
T=M.trous_(); f=lambda v:np.round(v,2).tolist()
print("trous",len(M.TROUS_HAUT),len(M.TROUS_BAS),"tige", f(M._REP["tige"][:3,3]),"n",f(M._REP["tige"][:3,2]),"x",f(M._REP["tige"][:3,0]))
g=M.rep_pene("PP_PENE_AR"); h=np.linalg.inv(M._REP["PP_PENE_AR"])@g; print("pene_ar dans sa fente",np.round(h,2).tolist(), MV.PENES["PP_PENE_AR"])
A,B=MV.TIGE; S=M.sur_cadre(M.s_y(float(A[1])+.60,False),M.D_SUP); print("ferrure",f(S[:3,3]),"X",f(S[:3,0]),"Y",f(S[:3,1]),"Z",f(S[:3,2]),"A local",f((np.linalg.inv(S)@[*A,1])[:3]))
print("bague",f(M.sur_cadre(M.s_y(1.73,False),M.D_BAGUE)[:3,3]),f(M.sur_cadre(M.s_y(1.73,False),M.D_BAGUE)[:3,2]))
P1=F.matrice(*F.AXES["PORTE_PILOTE"]); 
# jeu de la tige avec l'habillage de l'encadrement et avec la garniture de la porte
s=np.arange(104,120,.25); Hb=M.habit(s); q,w,_=M.au(s); pts=[]
for i in range(len(s)):
    h=Hb[i][:10]; c=np.concatenate([h[k]+(h[k+1]-h[k])*np.linspace(0,1,12)[:,None] for k in range(9)]); pts.append(K.point(q[i][None]+c[:,:1]*w[i][None],c[:,1]))
pts=np.concatenate(pts)
for k in (.001,.02,.05,.1,.25,.5,.75,1):
    P=F.matrice(F.AXES["PORTE_PILOTE"][0],F.AXES["PORTE_PILOTE"][1],F.AXES["PORTE_PILOTE"][2]*k); b=F.applique(P,B[None])[0]; L=np.linalg.norm(b-A); u=np.linspace(0,1,200)[:,None]; l=A+(b-A)*u; d=np.linalg.norm(l[:,None]-pts[None],axis=2); i=d.min(1)
    inv=F.applique(np.linalg.inv(P),l); g=np.minimum(M.f_bas(inv),M.f_haut(inv)); j=(g<-.105).nonzero()[0]
    print("porte",k,"longueur %.2f"%L,"jeu encadrement (hors 0,3 in de la chape) %.2f a u=%.2f"%(i[u[:,0]*L>.3].min() if L>.3 else 9,float(u[i.argmin(),0])),"dans la porte a partir de", (float(u[j[0],0])*L if len(j) else None))

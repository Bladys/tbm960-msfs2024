exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_1/passage.py").read().split("o=G[\"gele_pieces6_porte/PP_GARNITURE_HAUT\"]")[0])
o=G["gele_pieces6_porte/PP_GARNITURE_HAUT"]; root=np.load(C+"root.npy"); T_=o["T"][np.isin(root[o["T"][:,0]],[6679,6703])]
pk=surf(dict(V=o["V"],T=T_),.06)
for n in ("gele_meca/PP_FERRURES_PORTE","gele_meca/PP_TRANCHE_CLAIRE","gele_pieces6_porte/PP_JOINT_GLACE","gele_meca/PP_PENE_HAUT"):
    P=surf(G[n],.06,boite=(cr,7)); d=cKDTree(P).query(pk)[0].min()*IN
    # derriere quelle face : cote du point le plus proche
    print("creux ->",n.split("/")[1],"%.1f mm"%d)
# boss seul (w>8 mm, hors face cabine) -> ferrures
S=[]
for x in np.arange(330,492,2.):
    s,_=coupe(o["V"],o["T"],x,(-2,70,-4,65))
    q=(s[:,None,0]+(s[:,1]-s[:,0])[:,None]*np.linspace(0,1,8)[None,:,None]).reshape(-1,2); q=q[(q[:,0]>6)&(q[:,0]<70)&(q[:,1]>5)&(q[:,1]<60)]
    P,t_,Wd,Mm=repere(x); S.append(P+(q[:,:1]*Wd-q[:,1:]*Mm)/IN)
S=np.concatenate(S); P=surf(G["gele_meca/PP_FERRURES_PORTE"],.06,boite=(cr,7)); d,i=cKDTree(P).query(S); k=d.argmin(); print("bossage (hors face cabine) -> ferrures %.1f mm"%(d[k]*IN))

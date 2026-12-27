# saillie de la prise de profil (vue de cote de la porte fermee), par rapport a l'arete du montant ; bandes ; place
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
Q=np.arange(-3,7.01,.2); sil=[]
g=np.stack(np.meshgrid(np.arange(20,23.4,.05),np.arange(-2.2,1.2,.025),indexing="ij"),-1).reshape(-1,2)
for q0 in Q:
    # point (x, q0, v) : a, y depuis (q, v)
    a=q0*.809+g[:,1]*.588-129.2; y=-q0*.588+g[:,1]*.809+22.2; f=C._par_paquets(f_haut,np.stack([g[:,0],y,a],1)); sil.append(g[f<0][:,1].min())
sil=np.array(sil); l=np.polyfit(Q[(Q<-1.3)|(Q>4.9)],sil[(Q<-1.3)|(Q>4.9)],1); s=np.polyval(l,Q)-sil; print("saillie de profil :",[(round(float(q),1),round(float(h),2)) for q,h in zip(Q,s)][::2]," max %.2f"%s.max())

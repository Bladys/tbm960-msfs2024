exec(open("com.py").read())
E=R["PP_ETIQUETTE_PRISE"]; EV,ET=E["v"],E["tv"]
exec("def pt_tri"+open("sec.py").read().split("def pt_tri")[1].split("cen=tOV")[0])
tri=V[T]; ct=cKDTree(tri.mean(1))
w=np.array([(i,j,10-i-j) for i in range(11) for j in range(11-i)])/10
S_=(EV[ET].transpose(0,2,1)@w.T).transpose(0,2,1)
fn=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
d=[];sg=[]
for i,face in enumerate(S_):
    for p in face:
        nb=ct.query(p,60)[1]; dd=pt_tri(p,tri[nb]); k=dd.argmin(); d.append(dd[k]*MM); sg.append(np.sign((p-tri[nb[k]].mean(0))@fn[nb[k]]))
d=np.array(d)*np.array(sg)
print("etiquette -> garniture : mini %.3f mediane %.3f maxi %.3f mm ; points sous la garniture %d ; %d triangles"%(d.min(),np.median(d),d.max(),(d<0).sum(),len(ET)))
dv=[];
for p in EV:
    nb=ct.query(p,60)[1]; dv.append(pt_tri(p,tri[nb]).min()*MM)
print("sommets : mini %.3f maxi %.3f"%(min(dv),max(dv)))
q,_=K.vers_carte(EV); vit=K.C("vitre_porte"); l,_d=vit.proche(q); c=np.load("axes.npy")[0]; lc=vit.proche(K.vers_carte(c[None])[0])[0][0]
# dimensions
P=EV-EV.mean(0); U,s,Vt=np.linalg.svd(P); print("dimensions %.1f x %.1f mm"%(np.ptp(P@Vt[0])*MM,np.ptp(P@Vt[1])*MM))
print("etiquette : x %+.0f a %+.0f mm du milieu du creux ; bas de la pointe a %.0f mm du haut du creux"%((l-lc).min(),(l-lc).max(),(l-lc).min()-50.2))
s_=np.load("saillie_v.npy"); vb=s_[0].astype(int); D=s_[1]; nb_=cKDTree(V[vb]).query(EV)[1]; print("saillie du bossage sous l'etiquette : max %.1f mm"%D[nb_].max())

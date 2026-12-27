exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
trous_()
z=np.load("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/haut.npz"); R=np.asarray(VERS_BLENDER)[:3,:3]; V=z["V"]/IN@R; N=z["N"]@R; F_=z["F"]; print(V.min(0),V.max(0))
k=(V[:,1]>15.6)&(V[:,2]>-140.5); r=REL(V); k&=(r[2]<-1.25); f=f_haut(V,1); print("zone",k.sum(),"ecart |f| centiles",np.percentile(np.abs(f[k]),[50,75,90,95,99]).round(3))
g=np.zeros((len(V),3)); i=np.nonzero(k)[0]; g[i]=np.stack([f_haut(V[i]+e,1)-f_haut(V[i]-e,1) for e in np.eye(3)*.035],1); g/=np.maximum(np.linalg.norm(g,axis=1),1e-9)[:,None]
C_=F_.ravel(); c=k[C_]; d=(N[c]*g[C_[c]]).sum(1); print("accord normales",np.percentile(d,[1,5,10,25,50]).round(3)); P_=V[C_[c]]
for nom,o in (("repere haut",(18.51,24.51,-131.71)),("prise",(20.37,21.32,-127.42)),("repere avant",(21.69,16.2,-121.2))):
    q=np.linalg.norm(P_-np.array(o),axis=1); s=np.nonzero(q<2.2)[0]; s=s[np.argsort(d[s])][:14]; print(nom); print([(P_[x].round(2).tolist(),round(float(d[x]),2),round(float(f[C_[c][x]]),3)) for x in s])
print("=====")
E_=np.array((12.76,21.94,-142.34)); T=V[F_]; G=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); G/=np.maximum(np.linalg.norm(G,axis=1),1e-12)[:,None]
kf=k[F_].all(1)&(np.abs(f[F_])<.02).all(1); ce=T.mean(1); vu=((E_-ce)*G).sum(1)>0; J=np.nonzero(kf&vu)[0]; print("triangles vus",len(J))
# ecart entre la normale interpolee au centre et la pente exacte au centre ; et ecart de la surface au centre
no=N.reshape(-1,3,3)[J].mean(1); no/=np.linalg.norm(no,axis=1)[:,None]; c0=ce[J]; ge=np.stack([f_haut(c0+e,1)-f_haut(c0-e,1) for e in np.eye(3)*.035],1); ge/=np.linalg.norm(ge,axis=1)[:,None]; an=np.degrees(np.arccos(np.clip((no*ge).sum(1),-1,1))); fc=f_haut(c0,1)
ar=np.linalg.norm(np.cross(T[J][:,1]-T[J][:,0],T[J][:,2]-T[J][:,0]),axis=1)/2; print("angle pondere aire centiles",np.percentile(np.repeat(an,np.maximum((ar*50).astype(int),1)),[50,75,90,95,99]).round(1),"ecart surface",np.percentile(np.abs(fc),[50,90,99]).round(3))
s=np.argsort(-an*ar)[:25]
for x in s: print(c0[x].round(2).tolist(),"angle %.0f aire %.2f f %.3f d %.2f"%(an[x],ar[x],fc[x],REL(c0[x:x+1])[2,0]), "coins", [round(float((N.reshape(-1,3,3)[J[x]][j]*(g[F_[J[x]][j]])).sum()),2) for j in range(3)])
print("=====2")
pr=np.array((18.51,24.51,-131.71)); q=np.linalg.norm(c0-pr,axis=1); s=np.nonzero(q<2.6)[0]; s=s[np.argsort(-an[s])][:12]
for x in s: print("repere",c0[x].round(2).tolist(),"angle %.0f aire %.2f f %.3f d %.2f"%(an[x],ar[x],fc[x],REL(c0[x:x+1])[2,0]))
# direction exacte autour du repere : pente lissee contre pente fine, le long de la face, pour voir un creux du champ lui-meme
for dy in np.arange(-3,3.01,.25):
    # pas le long du montant, face d'environ -3.3
    S=au([79.5+dy])[0]; w=au([79.5+dy])[1]; o=[]
    for e in (-.4,-.8,-1.2,-1.6,-2.0):
        d=np.arange(-3.9,-2.2,.005); gg=f_haut(K.point(S+e*w,d),1); i=np.nonzero(gg<=0)[0]; o.append(round(float(d[i[0]]),3) if len(i) else None)
    print("s %.2f"%(79.5+dy),K.point(S-1.2*w,-3.3)[0].round(1).tolist(),o)

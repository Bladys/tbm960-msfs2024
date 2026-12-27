exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_1/commun.py").read())
G=pickle.load(open(C+"geo.pkl","rb"))
cr=pickle.load(open(C+"creux.pkl","rb"))["c"]
def surf(o,pas=.08,boite=None):
    X=o["V"][o["T"]]
    if boite is not None: X=X[np.linalg.norm(X.mean(1)-boite[0],axis=1)<boite[1]]
    if len(X)==0: return np.zeros((0,3))
    n=np.clip((np.linalg.norm(X[:,1:]-X[:,:1],axis=2).max(1)/pas).astype(int)+1,1,20); L=[]
    for k in np.unique(n):
        i,j=np.meshgrid(range(k+1),range(k+1)); m=i+j<=k; b=np.stack([i[m],j[m]],1)/k; Y=X[n==k]
        L.append((Y[:,None,0]+b[None,:,:1]*(Y[:,None,1]-Y[:,None,0])+b[None,:,1:]*(Y[:,None,2]-Y[:,None,0])).reshape(-1,3))
    P=np.concatenate(L); _,i=np.unique(np.round(P/.04).astype(int),axis=0,return_index=True); return P[i]
from scipy.spatial import cKDTree
o=G["gele_pieces6_porte/PP_GARNITURE_HAUT"]
bo=surf(o,boite=(cr,3.6))
bo=bo[np.linalg.norm(bo-cr,axis=1)<3.4]; print("points de la prise",len(bo))
FIXM=("PP_CADRE","PP_CADRE_JOINT","PP_CADRE_VIS","PP_CORDON","PP_CORDON_BAS","PP_FERRURES_CADRE","PP_GACHES","PP_HABILLAGE_CLAIR","PP_HABILLAGE_GRIS","PP_SEUIL","PP_BAGUE_PICOTS")
fixes={k:surf(v,.15) for k,v in G.items() if (k.startswith("gele_meca/") and k.split("/")[1] in FIXM) or k.split("/")[1].startswith("PP6_")}
trees={k:cKDTree(v) for k,v in fixes.items() if len(v)}
ts=np.linspace(0,1,101); best={}
for t in ts:
    Q=K.ouvre(bo,t)
    for k,tr in trees.items():
        d=tr.query(Q,distance_upper_bound=4)[0].min()*IN
        if d<best.get(k,(9e9,0))[0]: best[k]=(d,t)
print("passage porte 0 a 100 % (101 pas) : pieces fixes les plus proches de la prise (mm, ouverture)")
for k,(d,t) in sorted(best.items(),key=lambda a:a[1][0])[:6]: print("   %-32s %.1f mm a %.0f %%"%(k,d,t*100))
print("pieces mobiles / de porte au repos :")
for k,v in G.items():
    n=k.split("/")[1]
    if n.startswith("PP6_") or n in FIXM or n=="PP_GARNITURE_HAUT": continue
    P=surf(v,.1,boite=(cr,7))
    if len(P)==0: continue
    d=cKDTree(P).query(bo)[0].min()*IN
    if d<40: print("   %-44s %.1f mm"%(k,d))
try:
    V=pickle.load(open(W_+"src/travail_porte/voisins.pkl","rb"))
    for a in V:
        if a[1]=="TABLETTE":
            P=np.asarray(a[4]); print("   tablette",a[2][:30],"%.1f mm"%(cKDTree(P).query(bo)[0].min()*IN))
except Exception as ex: print("voisins",ex)
# etiquette
E=G["gele_pieces6_porte/PP_ETIQUETTE_PRISE"]; X=E["V"][E["T"]]
k=24; i,j=np.meshgrid(range(k+1),range(k+1)); m=i+j<=k; b=np.stack([i[m],j[m]],1)/k
Pe=(X[:,None,0]+b[None,:,:1]*(X[:,None,1]-X[:,None,0])+b[None,:,1:]*(X[:,None,2]-X[:,None,0])).reshape(-1,3)
def pt_tri(P,T3):
    A,B,Cc=T3[:,0],T3[:,1],T3[:,2]; ab,ac=B-A,Cc-A; n=np.cross(ab,ac); n2=(n*n).sum(1)+1e-20; res=np.empty(len(P)); sg=np.empty(len(P)); un=n/np.sqrt(n2)[:,None]
    for s in range(0,len(P),60):
        p=P[s:s+60][:,None]; ap=p-A; w=(np.cross(ab,ap)*n).sum(2)/n2; v=(np.cross(ap,ac)*n).sum(2)/n2; ins=(w>=0)&(v>=0)&(w+v<=1)
        def seg(a,bb):
            e=bb-a; t=np.clip(((p-a)*e).sum(2)/((e*e).sum(1)+1e-20),0,1); return np.linalg.norm(a+t[...,None]*e-p,axis=2)
        d=np.where(ins,np.abs((ap*un).sum(2)),np.minimum(np.minimum(seg(A,B),seg(B,Cc)),seg(Cc,A))); i_=d.argmin(1); res[s:s+60]=d[np.arange(len(i_)),i_]; sg[s:s+60]=np.sign((ap[np.arange(len(i_)),i_]*un[i_]).sum(1))
    return res,sg
T3=o["V"][o["T"]]; ce=Pe.mean(0); T3=T3[np.linalg.norm(T3.mean(1)-ce,axis=1)<2.6]
d,s=pt_tri(Pe[::2],T3)
# signe par rapport au cote vu : normale moyenne de l'etiquette
CN=E["CN"][E["L"]]; ne=CN.reshape(-1,3).mean(0); ne/=np.linalg.norm(ne)
tn=np.cross(T3[:,1]-T3[:,0],T3[:,2]-T3[:,0])
print("ETIQUETTE -> surface : mini %.3f mm ; 5e centile %.3f ; mediane %.3f ; max %.3f ; part sous 0,3 mm : %.0f %% ; points passes derriere : %d"%(d.min()*IN,np.percentile(d,5)*IN,np.median(d)*IN,d.max()*IN,100*(d*IN<0.3).mean(),int(((s<0)&(d*IN>0.02)).sum())))
qe=E["V"]; L=np.ptp(qe,axis=0)*IN; print("sommets",len(qe),"materiau",E["mats"],"encombrement mm",L.round(1))
# joint de glace sur l'etiquette
J=surf(G["gele_pieces6_porte/PP_JOINT_GLACE"],.04,boite=(ce,3)); dj=cKDTree(J).query(Pe)[0]*IN; print("joint de glace -> etiquette : mini %.1f mm ; part de l'etiquette a moins de 3 mm : %.0f %%"%(dj.min(),100*(dj<3).mean()))
# distance du centre de l'etiquette au creux, sens de la pointe
uvV=None
if E["uv"] is not None:
    uv=np.zeros((len(E["V"]),2))
    for poly,lo in zip(E["polys"],E["ploops"]):
        for v_,l in zip(poly,lo): uv[v_]=E["uv"][l]
    A_=np.c_[uv,np.ones(len(uv))]; J_=np.linalg.lstsq(A_,E["V"],rcond=None)[0]; du,dv=J_[0],J_[1]; du/=np.linalg.norm(du); dv/=np.linalg.norm(dv)
    to=(cr-ce)/np.linalg.norm(cr-ce); print("UV : bas de l'image (-v) contre direction du creux : cos %.2f ; image en miroir vue de face ? %s ; centre etiquette -> centre creux %.0f mm"%((-dv)@to, "non" if np.cross(du,dv)@ne>0 else "OUI", np.linalg.norm(cr-ce)*IN))

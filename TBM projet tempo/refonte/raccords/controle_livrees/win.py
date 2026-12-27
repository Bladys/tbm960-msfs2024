import os,sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; os.environ["RS_TRAVAIL"]=T+"/raccords/controle_livrees/travail"
sys.path.insert(0,T+"/livree/outils"); import avion as A
d=np.load("travail/OUVRANTS_ALBD.npz"); pos=d["pos"]; key=d["key"]
L=A.complet(modules=("TBM960_FUSELAGE","TBM960_PORTES"),sans=(),garde=lambda m,n,ma,al: al=="TBM960_OUVRANTS_ALBD.png")
tri=np.unique(d["tri"]); P=L.P[tri]; N=L.N[tri].mean(1); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; c=P.mean(1)
def stat(name,m):
    if not m.any(): print(name,"vide"); return
    print("%-34s %5d tri  x %.2f..%.2f  y %.1f..%.1f  a %.1f..%.1f  normale x med %.2f (part nx>0.7: %.0f%%, nx<0: %.0f%%)"%(name,m.sum(),c[m,0].min(),c[m,0].max(),c[m,1].min(),c[m,1].max(),c[m,2].min(),c[m,2].max(),np.median(N[m,0]),100*(N[m,0]>.7).mean(),100*(N[m,0]<0).mean()))
cab=np.array([L.groupes[i]["noeud"] for i in L.g[tri]])
# boucle de la fenetre de porte cabine : interieur du pourtour
isc=cab=="PORTE_CABINE_MESH"
a,y=c[:,2],c[:,1]
amin,amax,ymin,ymax=a[isc].min(),a[isc].max(),y[isc].min(),y[isc].max()
inner=isc&(a>amin+6)&(a<amax-6)&(y>ymin+6)&(y<ymax-6)
stat("porte cabine, boucle de fenetre",inner)
stat("porte cabine, pourtour",isc&~inner)
isp=cab=="PORTE_PILOTE_MESH"
stat("porte pilote",isp)
sq=isp&(y<-2)&(y>-9)&(a>-130)&(a<-112)
stat("porte pilote petit carre approx",sq)
tmap=np.searchsorted(tri,d["tri"])
for name,m in (("boucle fenetre",inner),("pourtour cabine",isc&~inner),("pilote",isp),("petit carre",sq)):
    w=m[tmap]; print("%-20s %7d texels changes  avant %s apres %s"%(name,w.sum(),np.median(d["vb"][w],0).astype(int),np.median(d["va"][w],0).astype(int)))

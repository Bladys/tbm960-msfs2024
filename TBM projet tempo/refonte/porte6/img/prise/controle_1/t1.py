from m import *
o=a["PP_GARNITURE_HAUT"]; P,F=weld(o["V"],o["F"]); N,A,C=fn(P,F)
print("verts welded",len(P),"faces",len(F),"tri",sum(len(f)-2 for f in F),"mats",o["mats"],np.bincount(o["mi"]))
cid=comps(F,len(P))
for c in np.unique(cid):
    s=cid==c; v=np.unique(np.concatenate([F[i] for i in np.where(s)[0]]))
    E=edges([F[i] for i in np.where(s)[0]]); bnd=sum(len(x)==1 for x in E.values()); nm=sum(len(x)>2 for x in E.values())
    print("comp",c,"faces",s.sum(),"mat",set(o["mi"][i] for i in np.where(s)[0]),"bbox",np.round(P[v].min(0)),np.round(P[v].max(0)),"bnd",bnd,"nonmanif",nm)

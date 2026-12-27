import sys,numpy as np
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail/"; z=np.load(D+"nuage.npz"); q,M,n,nom=z["sad"],z["M"],z["n"],z["noms"]
def carte(motifs,s,a,h=.6,nmin=.6):
    g=np.array([any(m in x for m in motifs) for x in nom])[M]&(n<-nmin); p=q[g]; o=np.full((len(s),len(a)),np.nan)
    for i,ss in enumerate(s):
        gi=np.abs(p[:,0]-ss)<h; pi=p[gi]
        for j,aa in enumerate(a):
            k=np.abs(pi[:,1]-aa)<h
            if k.any(): o[i,j]=np.median(pi[k,2])
    return o
if __name__=="__main__":
    a=np.arange(-268,-96,6.); s=np.r_[np.arange(0,69,3.)]
    for c in (1,-1):
        for t,m in (("COQUE",["COCKPIT_COQUE"]),("PORTE",["PORTE_PILOTE_MESH|TBM960_PORTES_INT"]),("PAROIS",["CABINE_PAROIS"]),("PORTES",["PORTES_MESH|TBM960_PORTES_INT","PORTE_CABINE_MESH|TBM960_PORTES_INT","ISSUE_MESH"])):
            print(t,"cote",c); print("s\\a "+" ".join("%5d"%x for x in a))
            for ss,l in zip(s,carte(m,s*c,a)):
                if np.isfinite(l).any(): print("%3d "%ss+" ".join("  .  " if np.isnan(x) else "%5.2f"%-x for x in l))

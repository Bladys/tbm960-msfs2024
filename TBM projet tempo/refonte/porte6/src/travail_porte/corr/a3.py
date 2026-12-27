from com import *; import glob
d=json.load(open(T+"cockpit_d/integration/final/projet/model/TBM960_COCKPIT_LOD0.gltf")); N=d["nodes"]; par={c:i for i,n in enumerate(N) for c in n.get("children",[])}
i=next(k for k,n in enumerate(N) if n["name"]=="GAU_034"); ch=[]
while i is not None: ch.append((i,N[i]["name"])); i=par.get(i)
print("chaine",ch); ix={k for k,_ in ch}
for a in d.get("animations",[]):
    for c in a["channels"]:
        if c["target"].get("node") in ix: print("anim",a["name"],N[c["target"]["node"]]["name"],c["target"]["path"])
import pieces6_porte as M; C_,n,r=M.BUSE[1]; n=n/np.linalg.norm(n)
H,m,meta=monte()
for k,x in enumerate(meta):
    if x["noeud"] in("GAU_034","PP_BOUCHE_AIR") : 
        X=H[m==k].reshape(-1,3)-C_; h=X@n; R=np.linalg.norm(X-h[:,None]*n,axis=1)
        print(x["noeud"],x["mat"],"h",h.min().round(3),h.max().round(3),"r",R.min().round(3),R.max().round(3),[ (round(a,2),R[(h>=a)&(h<a+.2)].max().round(3)) for a in np.arange(-1.6,1.4,.2) if ((h>=a)&(h<a+.2)).any()])
print(BO if (BO:=None) else "")

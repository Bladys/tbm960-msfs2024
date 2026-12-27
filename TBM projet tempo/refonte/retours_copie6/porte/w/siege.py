import sys,numpy as np; sys.path.insert(0,"refonte/avion/src"); import gltf_np as G
P="cockpit_d/integration/final/projet/model/TBM960_%s_LOD0.gltf"; C=G.Modele(P%"COCKPIT")
an=[a for a in C.j["animations"] if any("SIE_0" in C.j["nodes"][c["target"]["node"]]["name"] and "_01" in C.j["nodes"][c["target"]["node"]]["name"] for c in a["channels"])]
for a in an: print(a["name"],[C.j["nodes"][c["target"]["node"]]["name"]+":"+c["target"]["path"] for c in a["channels"]][:6],max(float(C.lit(s["input"]).max()) for s in a["samplers"]))
def pts(pose):
    R=[]
    for n,k,mat,X,I in C.morceaux(pose):
        if n.startswith("SIE_") and "_01" in n: V=X/.0254; g=(V[:,0]>14)&(V[:,1]>-14)&(V[:,1]<4)&(V[:,2]>-132); R.append(V[g])
    return np.concatenate(R)
def prof(p,t):
    print(t,"a max",p[:,2].max().round(1)); 
    for y in range(-13,-2): 
        q=p[(p[:,1]>=y)&(p[:,1]<y+1)]
        if len(q): print("  y",y," ".join("x>%d a<%.1f"%(x,q[q[:,0]>x][:,2].max()) for x in (16,17,18,19,20) if (q[:,0]>x).any()))
prof(pts({}),"repos")
for a in an:
    f=max(float(C.lit(s["input"]).max()) for s in a["samplers"])
    for t in (0,1):
        p=pts({a["name"]:t*f}); print(a["name"],t,p.min(0).round(2),p.max(0).round(2))
M=G.Modele(P%"PORTES"); fin=5.3333; mx={}
for t in np.linspace(0,1,81):
    for n,k,mat,X,I in M.morceaux({"PORTE_PILOTE":t*fin}):
        if n.startswith("MP_"):
            V=X/.0254; 
            for x in (21,21.5,22,22.5,23,24): 
                q=V[(V[:,0]<x)&(V[:,2]>-126)]; mx[x]=max(mx.get(x,-99),q[:,1].max() if len(q) else -99)
            mx["a"]=(min(mx.get("a",(0,-200))[0],V[V[:,0]<23.5][:,2].min() if (V[:,0]<23.5).any() else 0),max(mx.get("a",(0,-200))[1],V[V[:,0]<23.5][:,2].max() if (V[:,0]<23.5).any() else -200))
print("haut du marchepied balaye y max selon x<",mx)

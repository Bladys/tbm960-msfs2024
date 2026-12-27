import sys,json,numpy as np
sys.path.insert(0,"cockpit_d/jeu"); import vise_cockpit as V
f="avion/projet/model/TBM960_FUSELAGE_LOD0.gltf"; j=json.load(open(f,encoding="utf-8")); N=j["nodes"]; P={c:i for i,n in enumerate(N) for c in n.get("children",[])}
i=next(i for i,n in enumerate(N) if n.get("name")=="PORTE_PILOTE_MESH"); A=[j["accessors"][q["attributes"]["POSITION"]] for q in j["meshes"][N[i]["mesh"]]["primitives"]]; o=np.zeros(3); k=i
while k is not None: o=o+np.array(N[k].get("translation",[0,0,0])); k=P.get(k)
lo=o+np.min([a["min"] for a in A],0); hi=o+np.max([a["max"] for a in A],0); print("boite porte",lo.round(3),hi.round(3))
C={}
for n in V.nom:
    if n and (n.startswith(("GAU_","SIE_006_01","DIS_0","PAL","VOL_0"))) and n.count("_")==1 or n in("SIE_006_01","SIE_006_02") :
        X=V.points(V.nom[n]); 
        if X: X=np.vstack(X); C[n]=((X.min(0)+X.max(0))/2)
E=np.array([.32,.566,-3.62])
for nom,E in (("oeil",np.array([.32,.566,-3.62])),("pose B",np.array([.28,.48,-3.55]))):
    L=[]
    for n,c in sorted(C.items()):
        if not n.startswith("GAU"): continue
        d=c-E; a=(lo-E)/d; b=(hi-E)/d; t0=np.minimum(a,b).max(); t1=np.maximum(a,b).min()
        if t0<=t1 and t1>0 and t0<1: L.append(n)
    print(nom,len(L),L)
print({n:C[n].round(3).tolist() for n in ("SIE_006_01","DIS_001","DIS_007","DIS_020","DIS_059","DIS_060") if n in C})
S=C["SIE_006_02"];print(S); print(sorted((round(float(np.linalg.norm(c-S)),3),n,c.round(3).tolist()) for n,c in C.items() if n.startswith("DIS"))[:5])

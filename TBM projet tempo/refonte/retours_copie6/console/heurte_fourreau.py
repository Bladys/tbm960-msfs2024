exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/console/heurte_casier.py",encoding="utf-8").read().split("P=cKDTree")[0])
import gltf_ecrit; d=gltf_ecrit.Doc(T+"refonte/retours_copie6/console/essai/tab/TBM960_TABLETTE_LOD0.gltf"); x={n["name"]:n for n in d.j["nodes"]}["TAB_LOGEMENT"]; F=np.vstack([((np.asarray(d.D[p["attributes"]["POSITION"]],float)+x["translation"])/.0254)[np.asarray(d.D[p["indices"]]).reshape(-1,3).astype(int)] for p in d.j["meshes"][x["mesh"]]["primitives"]]); F=CN.B.uv(F)
print("fourreau couche contre le casier :",len(perce(F,A))+len(perce(A,F)))
for o in ES.OBJ:
    if o.name=="DRO_012_FIXE" or o.ou!="BAS": continue
    V=o.piece.v@o.M[:3,:3].T+o.M[:3,3]; V=V@Bi[:3,:3].T+Bi[:3,3]; Q2=V[np.array([(f[0],f[k],f[k+1]) for f in o.piece.f for k in range(1,len(f)-1)])]; g=((Q2.max(1)>F.reshape(-1,3).min(0))&(Q2.min(1)<F.reshape(-1,3).max(0))).all(1)
    if g.any(): print(o.name,int(g.sum()),len(perce(F,Q2[g]))+len(perce(Q2[g],F)))
for i,n in enumerate(N):
    if "TABLETTE" in n or "PLANCHE_CENTRE" in n: continue
    print(n,len(perce(F,Q[K==i]))+len(perce(Q[K==i],F)))

import sys; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; exec(open("refonte/retours_copie8/porte/porte_np.py",encoding="utf-8").read().split("L=")[0]) if 0 else None
import types
for n in ("bpy","mathutils","mathutils.bvhtree"): sys.modules.setdefault(n,types.ModuleType(n))
sys.modules["mathutils"].Matrix=sys.modules["mathutils"].Vector=object; sys.modules["mathutils.bvhtree"].BVHTree=object
import numpy as np, pieces6_porte as PO
m,D=PO.plaque(); T,N,tt=PO._M["plaque"]; IN=25.4
for d in D: print(d["nom"],"l %.2f h %.2f po"%(d["l"],d["h"]),{k:v for k,v in d.items() if k not in("nom","l","h")})
k=len(T[0]); mil=np.argmin(abs(tt-PO.U_PLI)); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(T[mil],axis=0),axis=1))]*IN
for j in range(0,k,2): h=np.r_[0,np.cumsum(np.linalg.norm(np.diff(T[:,j],axis=0),axis=1))]*IN+tt[0]; e=np.linalg.norm(np.diff(T[:,j],axis=0),axis=1)*IN; v=tt[1:][e>.05]; print("%d s %.0f mm : de %.1f a %.1f"%(j,s[j],v[0] if len(v) else 0,v[-1] if len(v) else 0),end=" | ")
import json
f="refonte/porte6/montage/fus/modules/mod_porte_pilote.json"; j=json.load(open(f,encoding="utf-8")); new={d["nom"]:d for d in D}; n=0
for x in j["decors"]:
    if x["nom"] in new:
        d=new[x["nom"]]; print("\n",x["nom"],{k:x[k] for k in ("l","h","o")})
        for k in ("o","n","x"): x[k]=[float(v) for v in d[k]]
        x["l"],x["h"]=float(d["l"]),float(d["h"]); n+=1
assert n==2; json.dump(j,open(f,"w",encoding="utf-8"),ensure_ascii=False); print("json",n,[(d["nom"],round(d["l"],2),round(d["h"],3)) for d in D])

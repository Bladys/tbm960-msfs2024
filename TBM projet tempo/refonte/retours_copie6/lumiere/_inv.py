import numpy as np, json, sys
D="refonte/retours_copie6/lumiere/"; sys.path.insert(0,"cockpit_d/socle")
import ast,re
src=open("cockpit_d/socle/ensemble.py",encoding="utf-8").read(); SANS=eval(re.search(r'^SANS = (\(.*?\)); VITRES',src,re.M).group(1)); VITRES=eval(re.search(r'VITRES = (\(.*\))$',src,re.M).group(1))
z=np.load("cockpit_d/zones/coque/travail/ext_mesh.npz"); print("ext_mesh : gardes")
F={r["n"]:r for r in json.load(open(D+"fus/inventaire.json"))}
for n in sorted({x[:-2] for x in z.files if x.endswith("|v")}):
    v=z[n+"|v"]; g="  -" if n.startswith(SANS) or n in VITRES or n.startswith(("VITRE_HUBLOT_F","VITRE_HUBLOT_R")) else "GARDE"
    if v[:,2].max()<-175: continue
    r=F.get(n); print(g,n,np.round(v.min(0)).astype(int),np.round(v.max(0)).astype(int),"| fus1:",(r["atlas"],r["os"]) if r else None)
print("fus1 a>-175, atlas interieurs")
for n,r in sorted(F.items(),key=lambda e:(e[1]["atlas"],e[0])):
    if r["mx"][2]>-175 and r["atlas"] not in "ABFKHNIJUE": print(r["atlas"],r["os"],n,r["mn"],r["mx"],r["f"],"J" if r["jumeau"] else "")

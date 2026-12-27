from com import *
P,col,DE=pickle.load(open(T+"refonte/porte6/src/travail_porte/blend.pkl","rb"))
s=0
for r in P: print(r[0],r[1],len(r[4])); s+=len(r[4])*(r[1]!="FUSELAGE")
print("mobile a moi",s)
H,m,meta=monte(); from collections import Counter; C1=Counter()
for k,x in enumerate(meta):
    if x["g"] and x["g"].startswith(("PORTE_PILOTE","PP_")): C1[(x["module"],x["noeud"],x["mat"],"neuf" if x["neuf"] else "vieux")]+=int((m==k).sum())
for k,v in C1.most_common(): print(v,k)
print(sum(C1.values()),"vieux",sum(v for k,v in C1.items() if k[3]=="vieux"))

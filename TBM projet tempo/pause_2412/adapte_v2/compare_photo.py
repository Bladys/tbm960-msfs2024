import json,sys,collections
a=json.load(open("pause_2412/adapte_v2/photo_avant.json")); b=json.load(open("pause_2412/adapte_v2/photo_apres.json"))
n=[k for k in b if k not in a]; m=[k for k in a if k not in b]; c=[k for k in a if k in b and a[k]!=b[k]]
f=lambda L:[k for k in L if "/pause_2412/adapte_v2/" not in k]
print(len(a),"->",len(b),"; hors de mon dossier adapte_v2 : nouveaux",len(f(n)),", disparus",len(f(m)),", changes",len(f(c)))
for t,L in(("nouveau",n),("disparu",m),("change",c)):
    for k in f(L)[:25]: print("  ",t,k)

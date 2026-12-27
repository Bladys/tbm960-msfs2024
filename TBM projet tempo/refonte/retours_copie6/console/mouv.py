import json,glob,os; T="cockpit_d/"
m={x["noeud"]:x for x in json.load(open(T+"zones/console/sortie/mouvements.json",encoding="utf-8"))}
for f in sorted(glob.glob(T+"integration/travail/*/mouvements.json"),key=os.path.getmtime):
    r={x["noeud"]:{k:v for k,v in x.items() if k!="zone"} for x in json.load(open(f,encoding="utf-8")) if x.get("zone")=="console"}
    print("==",f,len(r),"absents de l'export",sorted(set(m)-set(r)),"differents",[n for n in r if r[n]!=m.get(n)])
    der=r
for n in der:
    if der[n]!=m.get(n):
        for k in set(der[n])|set(m[n]):
            if der[n].get(k)!=m[n].get(k): print(n,k,"\n  export :",der[n].get(k),"\n  sortie :",m[n].get(k))

import json,re,collections
d=json.load(open("cockpit_d/comportements/commandes.json",encoding="utf-8")); L=d["commandes"]; J=d["jeux_de_positions"]; V=collections.OrderedDict(); sans=[]
for c in L:
    v=c.get("variable") or ""; ty=str(c.get("gabarit") or "")
    if v.startswith("L:1:"): V.setdefault(v[11:],[]).append(c)
    elif c["code"].startswith("DIS_") and "LINE BREAKER" in v: pass
    else: sans.append((c["composant"],v[:46] or ty.replace("ASOBO_CT_","")[:14]))
for v,C in V.items():
    c=C[0]; eff=sorted(set(re.findall(r"([\w.]+) \(>([LK]:[\w:]+)"," ".join(c.get("codes",{}).values())))); print(v,"|",c.get("jeu","-"),"|",(c.get("repos") or "-"),"|"," ".join("%s>%s"%(a,b.replace("L:1:TBM960_","")) for a,b in eff)[:90])
print("SANS",len(sans)); print("; ".join("%s=%s"%x for x in sans if x[1]!="")[:3800]); print({k:len(v) if hasattr(v,'__len__') else v for k,v in list(J.items())[:40]}); print("DISJ",sum(1 for c in L if "LINE BREAKER" in (c.get("variable") or "")))

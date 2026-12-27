import json
d=json.load(open("inventaire_pieces.json",encoding="utf-8")); L=d if isinstance(d,list) else d.get("pieces",d)
g={}
for p in L: g.setdefault(p["groupe"],[]).append(p)
print({k:len(v) for k,v in g.items()})
for p in g.get("CABINE",[]): print(p["nom"],"|",p.get("libelle"),"|",[round(v,2) for v in p["lo"]],[round(v,2) for v in p["hi"]],p["triangles"])
s=json.load(open("sections.json",encoding="utf-8")); s=s if isinstance(s,list) else s.get("sections",s)
print(type(s),len(s)); print(json.dumps(s[8] if isinstance(s,list) else list(s.items())[8],ensure_ascii=False)[:2500])

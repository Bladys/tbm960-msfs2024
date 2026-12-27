import json,sys
for z in ("coque","sieges"):
    j=json.load(open("cockpit_d/socle/ensemble/%s.json"%z,encoding="utf8")); print(z,j["heure"],"mediane",round(j["mediane"],3),[round(q,2) for q in j["quantiles"]]); p=j["pieces"]; print("  ",", ".join("%s %.2f"%(k,v) for k,v in list(p.items())[:26]))

import json,glob,sys
R={}; n=0
for f in glob.glob(sys.argv[1]+"_*_suivi.json"):
    F,r=json.load(open(f)); n+=len(F)
    for k,v in r.items(): R.setdefault(k,[]).extend(v)
print(n,"vues faites sur 36")
for k,v in sorted(R.items(),key=lambda q:-max(e["cm2"] for e in q[1]))[:int(sys.argv[2]) if len(sys.argv)>2 else 30]: e=max(v,key=lambda e:e["cm2"]); print("%6.0f cm2  %-62s %-12s ombre %.2f %s"%(e["cm2"],k[:62],e["vue"],e["ao"],e["point"]))

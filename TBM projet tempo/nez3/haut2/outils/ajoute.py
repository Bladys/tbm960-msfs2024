import json
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
c=json.load(open(W+"/nez3/haut2/cameras.json")); v=json.load(open(W+"/nez3/haut2/vues.json"))
c2=json.load(open(W+"/nez3/train_haut/cameras.json")); v2=json.load(open(W+"/nez3/train_haut/vues.json"))
c["z1"]=c2["z1"]; 
for k in ("z1ljcq","z1large"): v[k]=v2[k]
json.dump(c,open(W+"/nez3/haut2/cameras.json","w")); json.dump(v,open(W+"/nez3/haut2/vues.json","w"))

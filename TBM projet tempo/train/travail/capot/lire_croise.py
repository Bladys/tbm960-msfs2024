import json,sys
a=json.load(open(sys.argv[1])); ref=json.load(open(sys.argv[2])) if len(sys.argv)>2 else {}
for k,v in sorted(a.items(),key=lambda x:x[0]):
    r=ref.get(k); 
    if r and abs(r["n"]-v["n"])<=max(2,.06*r["n"]): continue
    print("%-52s %4d %s x %.2f %.2f y %.2f %.2f a %.2f %.2f  %s"%(k,v["n"],"(avant %d)"%r["n"] if r else "",v["lo"][0],v["hi"][0],v["lo"][1],v["hi"][1],v["lo"][2],v["hi"][2]," ".join(v["etats"][:9])+(" ...%d"%len(v["etats"]) if len(v["etats"])>9 else "")))
for k in ref:
    if k not in a: print("   disparu",k,ref[k]["n"])

import json,sys,os,glob
def tri(f):
    g=json.load(open(f,encoding="utf-8")); n=0; ps={}
    for m in g["meshes"]:
        for p in m["primitives"]:
            a=g["accessors"][p["indices"]]["count"]//3; n+=a; ps[m["name"]]=ps.get(m["name"],0)+a
    return n,ps
A,B=sys.argv[1:3]
for f in sorted(glob.glob(B+"/*HELICE*.gltf")):
    b,pb=tri(f); o=os.path.join(A,os.path.basename(f)); a,pa=tri(o) if os.path.exists(o) else (0,{})
    print("%-40s avant %7d  apres %7d  %+.1f %%"%(os.path.basename(f),a,b,100*(b/a-1) if a else 0)); print("      ",{k:(pa.get(k),v) for k,v in pb.items()})

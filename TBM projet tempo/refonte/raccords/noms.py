import bpy, json, glob, os, collections
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/assemblage/fus/modules/"; C=collections.defaultdict(list)
for f in sorted(glob.glob(D+"mod_*.blend")):
    m=os.path.basename(f)[4:-6]
    with bpy.data.libraries.load(f) as (s,d): N=set(s.objects)
    O=json.load(open(f[:-6]+".json",encoding="utf8"))["ordre"]
    q=[n for n in O if n not in N]
    print("NOM",m,len(N),len(O),"absents",q[:8],len(q),"longs",[n for n in O if len(n)>62])
    for n in N: C[n].append(m)
print("NOM doubles",[(n,m) for n,m in C.items() if len(m)>1][:20])

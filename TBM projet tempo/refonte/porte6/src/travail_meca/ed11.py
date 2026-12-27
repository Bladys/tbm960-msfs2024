D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_meca/"
s=open(D+"passages.py").read(); i=s.index('    for n,g in (("porte_haut"'); j=s.index("AT=set()")
s=s[:i]+'''    with bpy.data.libraries.load(T+"refonte/porte6/sortie/pieces6_porte.blend") as (a,b): b.objects=[n for n in a.objects if not n.endswith("_D")]
    for o in b.objects:
        if o.type=="MESH": P.append((o.name+"*",o["groupe"])+lit(o))
'''+s[j:]
s=s.replace('pt=lambda M,c:','''print("meme groupe, mes pieces contre celles de pieces6_porte :"); ab={}
for x in P:
    for y in P:
        if x[0].endswith("*") or not y[0].endswith("*") or x[1]!=y[1] and not (x[1].startswith("PP_PENE") and y[1]=="PORTE_PILOTE") or y[0].startswith(("PEAU","VITRE","MP_","PP_PEAU","PP_BRAS","PP_POCH","PP_BOSS")): continue
        for w in(x,y):
            if w[0] not in ab: ab[w[0]]=BVHTree.FromPolygons(w[2].tolist(),w[3].tolist())
        o=ab[x[0]].overlap(ab[y[0]])
        if o: q=np.array([y[2][y[3][k]].mean(0) for _,k in o]); print("   ",x[0],y[0],len(o),q.min(0).round(1),q.max(0).round(1))
pt=lambda M,c:''',1); open(D+"passages.py","w").write(s)
s=open(D+"rend.py").read(); i=s.index("    import peau as K"); j=s.index("for m in bpy.data.materials:")
s=s[:i]+'''    with bpy.data.libraries.load(T+"refonte/porte6/sortie/pieces6_porte.blend") as (a,b): b.objects=list(a.objects)
    for o in b.objects:
        if o.type=="MESH": bpy.context.scene.collection.objects.link(o); o["os"]=o["groupe"]
'''+s[j:]; open(D+"rend.py","w").write(s)

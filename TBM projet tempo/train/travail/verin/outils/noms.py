import sys, bpy
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L={}
for o in bpy.data.objects:
    if o.type=="MESH": L.setdefault((o.get("module","-"),o.get("os","-")),[]).append(o.name)
for k in sorted(L,key=str): print(k,len(L[k]),", ".join(sorted(L[k]))[:1500])

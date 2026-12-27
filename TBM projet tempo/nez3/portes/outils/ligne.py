import bpy, sys, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; sys.path.insert(0,A[1]); import pieces_capot as PC
bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
o=bpy.data.objects["PORTE_G_INT"]; me=o.data; k=[i for i,m in enumerate(me.materials) if m.name.split(".")[0]=="composite_int"][0]
V=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",V); V=V.reshape(-1,3)/IN; V=np.stack([V[:,0],V[:,2],-V[:,1]],1)
use=set()
for p in me.polygons:
    if p.material_index==k: use.update(p.vertices)
D={}
for i in use:
    p=V[i]; s=-3.85-p[2]
    if not 42<s<48: continue
    l=float(PC.abscisse(s,y=float(p[1]))) if p[1]<11 else float(PC.abscisse(s,x=float(p[0]))); q=PC.pt(s,l,1,0); d=float((q-p)@PC.normale(s,l,1))
    if abs(d-.14)<.03: D.setdefault(round(l,1),[]).append((round(s,2),round(d,3)))
L=sorted(D); print("lignes l :",[(l,len(D[l])) for l in L]); ss=sorted({a for l in L for a,_ in D[l]}); print("stations s :",ss[:20])

import bpy, sys, numpy as np
f=sys.argv[sys.argv.index("--")+1]
with bpy.data.libraries.load(f) as (a,b): b.objects=[n for n in a.objects if n.startswith("IMMAT_DERIVE") or n.startswith("IMMAT_GOUVERNE")]
D={}
for o in b.objects:
    m=o.data; V=np.zeros(3*len(m.vertices)); m.vertices.foreach_get("co",V); V=V.reshape(-1,3)/.0254; D[o.name]=np.stack([V[:,0],V[:,2],-V[:,1]],1); print(o.name,len(V),D[o.name].min(0).round(2),D[o.name].max(0).round(2))
for q in ("DERIVE","GOUVERNE"):
    g,d=D["IMMAT_%s_G"%q],D["IMMAT_%s_D"%q]
    if len(g)!=len(d): print(q,"tailles",len(g),len(d)); continue
    e=np.abs(np.abs(g[:,0])-np.abs(d[:,0])); k=np.argsort(-e)[:14]; print(q,"ecart gauche droite max",e.max().round(3)); 
    for i in k: print("   G",g[i].round(2),"D",d[i].round(2))

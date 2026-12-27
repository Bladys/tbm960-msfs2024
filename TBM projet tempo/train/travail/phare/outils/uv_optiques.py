# apres rangement : densite reelle par objet, empilement des optiques, etirement
import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src"); sys.dont_write_bytecode=True
import bpy, numpy as np, atlas as AT
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); print("ppi",{k:round(v,1) for k,v in bpy.context.scene.items() if k.startswith("ppi_")})
for o in bpy.data.objects:
    if o.type!="MESH" or not o.name.startswith("PHARE"): continue
    C=AT.coins(o.data); f=C["a3"]>1e-4; d=np.sqrt(C["au"][f]*4096**2/C["a3"][f]); w=C["a3"][f]; i=np.argsort(d); c=np.cumsum(w[i])/w.sum(); q=lambda p: d[i][np.searchsorted(c,p)]
    print("UV %-16s densite demandee %.1f : px/in p5 %.0f  median %.0f  p95 %.0f ; ilots %d ; aire %.1f in2"%(o.name,o["densite"],q(.05),q(.5),q(.95),AT.ilots(C).max()+1,w.sum()))
    if o.name=="PHARE_OPTIQUES":
        n=C["nl"]//8; u=C["uv"].reshape(8,n,2); print("   ecart UV entre les huit optiques :",float(np.abs(u-u[0]).max())*4096,"px")

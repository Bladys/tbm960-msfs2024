# dehors.py fichier.blend : points de mes pieces qui sortent de la peau (depassement en pouces)
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np, bpy, surface_fuselage as S
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/cabine/"+A[0]); pre=A[1] if len(A)>1 else "CABINE_"
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!="MESH" or not (o.name.startswith(pre) or o.name.startswith("ETIQUETTE_CAB")): continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; H=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254
    # depassement lateral : |x| moins |x| de la peau a la meme hauteur, et vertical au-dessus / au-dessous
    y=np.clip(H[:,1],-24,34); X=np.abs(np.asarray(S.flanc(y,H[:,2],1,0.0))[:,0]); d=np.abs(H[:,0])-X; i=int(np.argmax(d))
    if d[i]>-1.0: print("%-32s %6.2f  en (%.1f, %.1f, %.1f)  n>-.6 : %d  n>-.15 : %d"%(o.name,d[i],*H[i],int((d>-.6).sum()),int((d>-.15).sum())))

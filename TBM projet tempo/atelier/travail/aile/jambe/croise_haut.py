# train rentre : hauteur de chaque piece sous l'extrados (G.y_haut), jambe et roue ; blender --background --python croise_haut.py -- ens.blend etats=...
import sys, os
R='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'
sys.dont_write_bytecode=True; sys.path[:0]=[R+'commun',R+'aile']
import chemin, famille as FA, file_attente
import bpy, numpy as np
import mouvement as K, cotes_aile as G
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q=dict(a.split("=",1) for a in A[1:]); IN=.0254
E=[dict((k,float(v)) for k,v in (z.split(":") for z in e.split(","))) for e in Q.get("etats","train:1").split("/")]
for et in E:
    M=K.etat(**{**K.CLES,**et}); L=[]; B=[]
    for o in bpy.data.objects:
        if o.type!="MESH" or "os" not in o or o.get("module","")!="jambe": continue
        me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3); c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
        if o["os"] in K.CHAINES: c=K.deforme(o["os"],{**K.CLES,**et}[K.CHAINES[o["os"]]["cle"]],c,M)
        else: m=M.get(o["os"],np.eye(4)); c=c@m[:3,:3].T+m[:3,3]
        m=np.asarray(G.y_haut(c[:,0],c[:,2]),float)-c[:,1]; i=int(m.argmin()); L.append((float(m[i]),o.name,c[i])); b=c[:,1]-np.asarray(G.y_bas(c[:,0],c[:,2]),float); j=int(b.argmin()); B.append((float(b[j]),o.name,c[j]))
    print("ETAT",et)
    for q in sorted(L,key=lambda t:t[0])[:9]: print("  sous l'extrados %.3f  %-28s (%.2f %.2f %.2f)"%(q[0],q[1],*q[2]))
    for q in sorted(B,key=lambda t:t[0])[:7]: print("  au-dessus de l'intrados %.3f  %-28s (%.2f %.2f %.2f)"%(q[0],q[1],*q[2]))

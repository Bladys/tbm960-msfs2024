# -*- coding: utf-8 -*-
"""faces tournees a l'envers d'une piece fermee : test de parite"""
import sys; W=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode=True; sys.path[:0]=[W+"/commun",W+"/aile"]
import chemin, famille as FA, file_attente, bpy, bmesh, mathutils, numpy as np, cotes_aile as G
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
for z in a[1].split(","):
    n,k=z.split(":"); o=bpy.data.objects[n]; bm=bmesh.new(); bm.from_mesh(o.data); M=o.matrix_world; tr=BVHTree.FromBMesh(bm); mal=[]
    def h(v): w=M@v; return np.array([w.x,w.z,-w.y])/.0254
    for f in bm.faces:
        c=f.calc_center_median(); nn=f.normal
        if nn.length<.5: continue
        p=c-nn*3e-5; r_=[]
        for d in (mathutils.Vector((.31,.77,.55)),mathutils.Vector((-.62,.21,-.75)),mathutils.Vector((.11,-.9,.42))):
            q=p.copy(); m=0
            while True:
                r=tr.ray_cast(q,d)
                if r[0] is None or m>60: break
                m+=1; q=r[0]+d.normalized()*1e-6
            r_.append(m%2)
        if sum(r_)<2: mal.append((np.array(G.RAILS[k].sht(h(c))).round(1).tolist(), round(f.calc_area()/.0254**2,4)))
    print(n,"faces",len(bm.faces),"bords ouverts",sum(len(e.link_faces)!=2 for e in bm.edges),"a l'envers",len(mal),mal[:12]); bm.free()

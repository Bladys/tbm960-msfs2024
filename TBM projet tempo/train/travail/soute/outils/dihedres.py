# angles entre faces voisines, par objet : repere les objets ou une arete franche (80 a 100 degres) reste lissee, ou l'inverse
import bpy, bmesh, sys, math, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
for o in sorted([o for o in bpy.data.objects if o.type=="MESH"],key=lambda o:o.name):
    me=o.data; bm=bmesh.new(); bm.from_mesh(me); L=[]; S=[]
    for e in bm.edges:
        if len(e.link_faces)==2: L.append(math.degrees(e.calc_face_angle(0))); S.append(e.smooth)
    L=np.array(L); S=np.array(S); h=np.histogram(L[S],[0,10,20,30,35,40,45.1,60,75,95,181])[0]; lisse=L[S].max() if S.any() else 0
    print("%-24s max lisse %5.1f  lisses par tranche 0/10/20/30/35/40/45/60/75/95 : %s"%(o.name,lisse,list(h))); bm.free()

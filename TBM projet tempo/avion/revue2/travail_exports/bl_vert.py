import bpy,sys,math,json
from mathutils import Vector
from collections import Counter
A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=A[0])
sc=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
G=lambda x,y,z:Vector((x,-z,y))
o=G(.29,.64,-3.434)
# vue haut (tangage 55, fov vertical 75, 1200x760), et vue avant ; premier objet touche
def vue(ta,cap=0):
    ta=math.radians(ta);cap=math.radians(cap);f=Vector((-math.sin(cap)*math.cos(ta),math.sin(ta),math.cos(cap)*math.cos(ta)));up=Vector((0,1,0));r=f.cross(up).normalized();u=r.cross(f);h=math.tan(math.radians(37.5));C=Counter();ex={}
    for j in range(0,760,10):
        for i in range(0,1200,10):
            d=f+r*((i+.5-600)/380*h)+u*((380-j-.5)/380*h);d=G(*d).normalized();p=o+d*.02
            for _ in range(6):
                ok,loc,n,idx,ob,m=sc.ray_cast(dg,p,d)
                if not ok: C['CIEL']+=1;break
                if ob.name.startswith(('VITRE_','PB_','GLACE')) and 'VITRE' in ob.name and 'CADRE' not in ob.name and 'JOINT' not in ob.name and 'MASTIC' not in ob.name: p=loc+d*.0005;continue
                C[ob.name]+=1;ex.setdefault(ob.name,(i,j));break
    return C,ex
for nom,a in (('haut',(55,)),('avant',(0,))):
    C,ex=vue(*a);print('VUE',nom,[(k,v,ex.get(k)) for k,v in C.most_common(25)],flush=True)
for px in ((16.2,31.8,-133.7),(15.1,32.5,-133.7),(17.4,30.9,-133.7)):
    t=G(*(q*.0254 for q in px));d=(t-o).normalized();ok,loc,n,idx,ob,m=sc.ray_cast(dg,o+d*.02,d);print('RAYON',px,ob.name if ok else None,[round(q/.0254,1) for q in (loc.x,loc.z,-loc.y)] if ok else None,'distance',round((loc-o).length,3) if ok else None)

import bpy, sys, numpy as np
IN=.0254; f=sys.argv[sys.argv.index("--")+1]; bpy.ops.wm.open_mainfile(filepath=f); np.set_printoptions(precision=1,suppress=True)
def tableau(x0,x1,y0,y1,a0,a1,titre):
    print("==",titre)
    for o in sorted(bpy.data.objects,key=lambda o:o.name):
        if o.type!="MESH": continue
        me=o.data; n=len(me.vertices); c=np.empty(n*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
        m=(c[:,0]>x0)&(c[:,0]<x1)&(c[:,1]>y0)&(c[:,1]<y1)&(c[:,2]>a0)&(c[:,2]<a1)
        if m.any(): q=c[m]; print("%-30s %5d  x %6.1f %6.1f  y %6.1f %6.1f  a %6.1f %6.1f"%(o.name[:30],m.sum(),q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),q[:,2].min(),q[:,2].max()))
tableau(-9,9,-27,-8,-76,-66,"derriere le train, x +-9, y -27..-8, a -76..-66")
tableau(-16,16,-30,-8,-100,-74.2,"derriere la cloison")

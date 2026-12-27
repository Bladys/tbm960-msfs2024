import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/porte_pilote/src")
import file_attente, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); bpy.context.scene.frame_set(0)
def pts(n):
    o=bpy.data.objects[n]; X=np.array([o.matrix_world@v.co for v in o.data.vertices])/.0254; return np.c_[X[:,0],X[:,2],-X[:,1]]
for n in ("CABINE_MUR_BAS_G","PP_HABILLAGE_GRIS"):
    P=pts(n); print(n,"bornes",P.min(0).round(1),P.max(0).round(1))
    for y0 in range(-16,14,3):
        k=(P[:,1]>=y0)&(P[:,1]<y0+3)&(P[:,2]<-140)&(P[:,2]>-165)&(P[:,0]>10); 
        if k.any(): Q=P[k]; i=Q[:,2].argmax(); j=Q[:,2].argmin(); m=Q[:,0]<19.6; print("  y %d a %d : bout avant a %.2f (x %.2f) ; bout arriere a %.2f (x %.2f)"%(y0,y0+3,Q[i,2],Q[i,0],Q[j,2],Q[j,0]), "cote cabine : a %.2f a %.2f"%(Q[m,2].min(),Q[m,2].max()) if m.any() else "")

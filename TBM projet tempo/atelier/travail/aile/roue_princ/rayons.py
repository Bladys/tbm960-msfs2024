import sys, os; sys.dont_write_bytecode=True
CO=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','commun'); sys.path.insert(0,os.path.normpath(CO))
import chemin, file_attente, bpy, numpy as np
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); np.set_printoptions(suppress=True,precision=3,linewidth=200)
for nom in A[1:]:
    o=bpy.data.objects[nom]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254
    r=np.hypot(c[:,1]+51.0871,c[:,2]+161.08); z=c[:,0]-76.70; k=np.round(np.c_[z,r],3); u,n=np.unique(k,axis=0,return_counts=True); print(nom); print('  '.join('z%.3f r%.3f x%d'%(a,b,m) for (a,b),m in zip(u,n) if m>5))

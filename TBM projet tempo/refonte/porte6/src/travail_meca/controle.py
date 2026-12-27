import bpy,sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
import numpy as np; bpy.ops.wm.open_mainfile(filepath=T+"refonte/porte6/sortie/mecanisme_essai.blend"); import pieces6_mecanisme as Z; st=[0,0]
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    me=o.data; me.calc_loop_triangles(); nl=len(me.loops); v=np.zeros(nl,int); me.loops.foreach_get("vertex_index",v); uv=np.zeros(nl*2); me.uv_layers[0].uv.foreach_get("vector",uv); uv=uv.reshape(-1,2); no=np.zeros(nl*3); me.corner_normals.foreach_get("vector",no); no=no.reshape(-1,3); co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)
    ex=len(np.unique(np.c_[v,np.round(uv,4),np.round(no,2)],axis=0)); t=np.array([l.loops[:] for l in me.loop_triangles]); P=co[v[t]]; U=uv[t]; c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(c,axis=1)/2; a=U[:,1]-U[:,0]; b=U[:,2]-U[:,0]; Au=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])/2; m=A>1e-8; d=np.sqrt(Au[m]/A[m])*.0254; fn=c[m]/(2*A[m])[:,None]; cs=(no[t][m]*fn[:,None]).sum(2)
    st[0]+=len(t); st[1]+=ex; print("%-20s tri %5d sommets %5d nuls %3d  UV/taille p5 %.2f med %.2f p95 %.2f  normales a l'envers %d  ecart normale-face max p99 %.0f deg"%(o.name,len(t),ex,(~m).sum(),*np.percentile(d,[5,50,95]),(cs<0).sum(),np.degrees(np.arccos(np.clip(np.percentile(cs,1),-1,1)))))
print("total",st)
l=np.arange(0,Z.TOUR,10.); J=[]
for x in l:
    a=Z.TR_.p(x,float(Z.TR_.w(x))*.4)[0]; n=Z.TR_.n(x,10.)[0]; g=[np.linalg.norm(a-Z.CL.p(*Z.CL.pied(a,x-25,x+25))[0])*25.4]; J.append(g[0])
print("tranche -> cadre : min %.1f med %.1f max %.1f mm"%(min(J),np.median(J),max(J)))
s=Z._st(16.0); c=Z.EX(s,Z.E_TUBE,Z.D0(s)+6.6); d=np.diff(np.r_[c,c[:1]],axis=0); q=d/np.linalg.norm(d,axis=1)[:,None]; an=np.degrees(np.arccos(np.clip((q*np.roll(q,-1,0)).sum(1),-1,1))); print("joint tube : angle entre segments max %.1f med %.1f deg, segments %d"%(an.max(),np.median(an),len(s)), "aux l",[int(v) for v in s[np.argsort(-an)[:6]]])

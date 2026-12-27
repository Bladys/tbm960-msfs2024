import bpy, sys, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; sys.path.insert(0,A[1]); import pieces_capot as PC
bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def som(n):
    o=bpy.data.objects[n]; me=o.data; V=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",V); V=V.reshape(-1,3); m=np.array(o.matrix_world); V=(V@m[:3,:3].T+m[:3,3])/IN
    # points ajoutes sur les aretes longues
    E=np.array([e.vertices[:] for e in me.edges]); a,b=V[E[:,0]],V[E[:,1]]; L=np.linalg.norm(b-a,axis=1); P=[V]
    for t in np.linspace(.05,.95,19): P.append((a+(b-a)*t)[L>.5])
    V=np.vstack(P); return np.stack([V[:,0],V[:,2],-V[:,1]],1)
def prof(n,x0,x1,y0,y1,s0,s1,dmax=2.0,pas=(1.0,1.0)):
    P=som(n); s=-3.85-P[:,2]; k=(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)&(s>s0)&(s<s1); D={}
    for p,s_ in zip(P[k],s[k]):
        l=float(PC.abscisse(s_,y=float(p[1]))) if p[1]<12 else float(PC.abscisse(s_,x=float(p[0]))); q=PC.pt(s_,l,1,0); d=float((q-p)@PC.normale(s_,l,1))
        if d<dmax:
            c=(round(s_/pas[0])*pas[0],round(l/pas[1])*pas[1]); D.setdefault(c,[]).append((d,l,p))
    print(n)
    for c in sorted(D):
        d=min(D[c],key=lambda e:e[0]); print('  s %.1f l %.1f : prof mini %.2f (l %.2f) en %s   n %d'%(c[0],c[1],d[0],d[1],np.round(d[2],2),len(D[c])))
prof("BATI_MOTEUR",18,26,6,15,64.5,70,1.2)
prof("FERRURES_VERTES",17,26,-6,-2,30,36,1.6,(.5,1))
print("fini")

# test de balayage de la porte : la rotation pure autour de la charniere amene chaque point mobile sur un arc (rayon, abscisse) constant.
# contact si, dans la meme case (r, s), de la matiere fixe se trouve devant (dans le sens de l'ouverture) de la matiere mobile.
import sys, os
SRC="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/"; sys.dont_write_bytecode=True; sys.path.insert(0,SRC)
import file_attente
import bpy, numpy as np
import mouvement_fus as MF, cotes_fuselage as F
if os.environ.get("AXE_PEAU"): F.AXES["PORTE_CABINE"]=((12.71,33.19,-196.0),(12.67,31.18,-240.0),-102.5)
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q=dict(a.split("=",1) for a in A[1:]); h=float(Q.get("pas",.06)); IN=.0254; MIN=float(Q.get("min",.03))
M=MF.etat(cabine=.10); A0,B0,ang=F.AXES["PORTE_CABINE"]; A0=np.array(A0,float); u=np.array(B0,float)-A0; u/=np.linalg.norm(u)
e1=np.array([0,-1.0,0]); e1-=(e1@u)*u; e1/=np.linalg.norm(e1); e2=np.cross(u,e1)
def rsf(P):
    v=P-A0; s=v@u; x,y=v@e1,v@e2; return np.hypot(x,y),s,np.arctan2(y,x)
p0=np.array([[25.0,0,-215.0]]); m=np.array(F.matrice(A0,np.array(B0,float),ang/100.0)); p1=p0@m[:3,:3].T+m[:3,3]; sg=np.sign(rsf(p1)[2]-rsf(p0)[2])[0]
MOB=("PORTE_CABINE",); par=lambda g: g=="PORTE_CABINE" or MF.GROUPES.get(g,{}).get("parent")=="PORTE_CABINE"
rng=np.random.default_rng(3); PT={True:[],False:[]}; NO={True:[],False:[]}
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o: continue
    g=o.get("os","FUSELAGE"); g=g if g in MF.GROUPES else "FUSELAGE"
    if g.startswith(("VERIN_CAB","CABLE_CAB")): continue
    mob=par(g); me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
    mt=np.array(M[g]) if g in M else np.eye(4); c=c@mt[:3,:3].T+mt[:3,3]
    if c[:,2].max()<-244 or c[:,2].min()>-190 or c[:,0].max()<8: continue
    me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); T=c[t.reshape(-1,3)]
    k=(T[:,:,2].min(1)<-190)&(T[:,:,2].max(1)>-244)&(T[:,:,0].max(1)>8); T=T[k]
    if not len(T): continue
    ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; n=np.maximum(1,np.ceil(ar/(h*h)*1.6)).astype(int); i=np.repeat(np.arange(len(T)),n); a,b=rng.random(len(i)),rng.random(len(i)); f=a+b>1; a[f],b[f]=1-a[f],1-b[f]; P=T[i,0]+a[:,None]*(T[i,1]-T[i,0])+b[:,None]*(T[i,2]-T[i,0])
    L=[]
    for q in range(3):
        d=np.linalg.norm(T[:,(q+1)%3]-T[:,q],axis=1); n=np.maximum(1,np.ceil(d/h*1.5)).astype(int); i=np.repeat(np.arange(len(T)),n); w=rng.random(len(i)); L.append(T[i,q]+w[:,None]*(T[i,(q+1)%3]-T[i,q]))
    P=np.concatenate([P]+L).astype(np.float32); PT[mob].append(P); NO[mob].append(o.name)
print("mobiles",len(NO[True]),sum(map(len,PT[True])),"fixes",len(NO[False]),sum(map(len,PT[False])))
r0,s0=8.0,-6.0; NR,NS=int(48/h),int(56/h); vide=1e9
gm=np.full(NR*NS,vide); im=np.full(NR*NS,-1); xm=np.zeros((NR*NS,3),np.float32); gf=np.full(NR*NS,-vide); jf=np.full(NR*NS,-1)
def grille(P):
    r,s,f=rsf(P.astype(float)); i=((r-r0)/h).astype(int); j=((s-s0)/h).astype(int); k=(i>=0)&(i<NR)&(j>=0)&(j<NS); return (i*NS+j)[k],sg*f[k],P[k]
for n,P in enumerate(PT[True]):
    c,f,P=grille(P); o=np.argsort(f)[::-1]; c,f,P=c[o],f[o],P[o]; m2=f<gm[c]; tmp=np.full(NR*NS,vide); tmp[c]=f; pi=np.full((NR*NS,3),0,np.float32); pi[c]=P; m2=tmp<gm; gm[m2]=tmp[m2]; im[m2]=n; xm[m2]=pi[m2]
for n,P in enumerate(PT[False]):
    c,f,P=grille(P); o=np.argsort(f); c,f=c[o],f[o]; tmp=np.full(NR*NS,-vide); tmp[c]=f; m2=tmp>gf; gf[m2]=tmp[m2]; jf[m2]=n
rr=(r0+(np.arange(NR*NS)//NS+.5)*h); V=(im>=0)&(jf>=0)&((gf-gm)*rr>.03); V2=V.reshape(NR,NS)
D=np.zeros((NR,NS)); E=V2.copy(); k=0
while E.any() and k<60:
    k+=1; D[E]=k; Z=np.zeros_like(E); Z[1:-1,1:-1]=E[1:-1,1:-1]&E[:-2,1:-1]&E[2:,1:-1]&E[1:-1,:-2]&E[1:-1,2:]; E=Z
D=D.ravel()*h; R={}
for c in np.nonzero(V)[0]:
    q=(NO[True][im[c]],NO[False][jf[c]]); d=D[c]
    if q not in R or d>R[q][0]: R[q]=(d,xm[c],(gf[c]-gm[c])*180/np.pi,R.get(q,(0,0,0,0))[3])
    R[q]=(*R[q][:3],R[q][3]+1)
for (a,b),(d,x,g,n) in sorted(R.items(),key=lambda v:-v[1][0]):
    if d>=MIN: print("BALAYAGE %-24s devant %-24s profondeur %.2f in  point mobile (%.1f, %.1f, %.1f)  apres %.1f deg  %d cases"%(a,b,d-h/2,*x,g,n))
print("RESULTAT balayage :",len([1 for v in R.values() if v[0]>=MIN]),"couple(s)")

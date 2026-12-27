"""volume.py -- fichier.blend [prefixes] : volume signe de chaque coque fermee (doit etre positif : normales vers l'exterieur)"""
import sys, bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); PRE=tuple((A[1] if len(A)>1 else "VITRE_,ISSUE_").split(",")); IN=.0254; nb=0; mau=0
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!="MESH" or not o.name.startswith(PRE): continue
    me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/IN; v=v-v.mean(0); r=list(range(n))
    # sommets confondus reunis (aretes vives dedoublees)
    cle={}; mm=[cle.setdefault(tuple(np.round(q,5)),i) for i,q in enumerate(v)]
    def f(i):
        while r[i]!=i: r[i]=r[r[i]]; i=r[i]
        return i
    P=[tuple(mm[i] for i in p.vertices) for p in me.polygons]
    for q in P:
        a=f(q[0])
        for w in q[1:]: r[f(w)]=a
    V={}; E={}
    for q in P:
        k=f(q[0]); x=v[list(q)]; s=sum(np.dot(x[0],np.cross(x[i],x[i+1])) for i in range(1,len(q)-1))/6
        V[k]=V.get(k,0)+s
        for i in range(len(q)):
            a,b=q[i],q[(i+1)%len(q)]; e=E.setdefault(k,{}); e[(min(a,b),max(a,b))]=e.get((min(a,b),max(a,b)),0)+1
    ferme={k:all(c%2==0 for c in E[k].values()) for k in V}; neg=[k for k in V if ferme[k] and V[k]<=0]; nb+=sum(ferme.values()); mau+=len(neg)
    print("%-26s ouvert=%s coques %3d, fermees %3d, volume negatif %d %s"%(o.name,o.get("ouvert",0),len(V),sum(ferme.values()),len(neg),[(np.round(v[k]+0,1).tolist(),round(V[k],4)) for k in neg][:3]))
print("coques fermees",nb,"a l envers",mau)

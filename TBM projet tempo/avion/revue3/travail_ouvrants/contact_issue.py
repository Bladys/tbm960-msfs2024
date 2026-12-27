import sys
T_="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_ouvrants/"
exec(open(T_+"contacts.py",encoding="utf-8").read().split("\nfor nom, E in JEUX.items():")[0])
n="ISSUE_REBORD"; REP=P[n]["w"].copy(); C0=P[n]["c"].copy(); L_=VERS@G0[n][:3,:3]
def mesure(lab,S_):
    pire=0
    for s in S_:
        pose({"ISSUE_SECOURS":s}); place(); R=paires([n],NOMS)
        for k,(a,b,X) in R.items():
            p,q=P[a],P[b]; TA=sorted({x[0] for x in X}); TB=sorted({x[1] for x in X}); d1,o1=profond(p,q,TA); d2,o2=profond(q,p,TB); D=max(d1,d2); pire=max(pire,D)
            V=np.unique(P[n]["t"][TA if a==n else TB].ravel()); r=REP[V]; oth=b if a==n else a; Q_=P[oth]; Vq=np.unique(Q_["t"][TB if a==n else TA].ravel()); rq=Q_["w"][Vq]
            if D>.02 or s%5==0: dit(lab,s,oth,"prof %.2f %.2f"%(d1,d2),"n",len(X),"rebord au repos",r.min(0).round(2),r.max(0).round(2),"autre",rq.min(0).round(2),rq.max(0).round(2))
    dit("==",lab,"pire %.2f"%pire)
mesure("actuel",range(40,71,2))
pl=(np.abs(REP[:,1]-6.41)<.07); dit("sommets de la plaque",int(pl.sum()),REP[pl].min(0).round(2) if pl.any() else "",REP[pl].max(0).round(2) if pl.any() else "")
for v in (.30,.50,.75):
    dw=np.zeros_like(REP); m=pl&(REP[:,0]<-22.2); dw[m,0]=v; P[n]["c"]=C0+dw@np.linalg.inv(L_).T; P[n]["M"]=None; mesure("bord exterieur recule de %.2f"%v,range(44,64,2))
# sens des coques ouvertes : ancien projet contre nouveau
import bmesh
def coques(chemin):
    bpy.ops.wm.open_mainfile(filepath=chemin); R={}
    for nom in ("PP_CADRE","PP_PHARE","PP_COUTURES","PP_FERRURES_PORTE","PP_POIGNEE_BOITE","PC_CADRE","CABINE_SURPIQURES_PILOTES","CABINE_SURPIQURES_PASSAGERS","ISSUE_CADRE","ISSUE_REBORD"):
        o=bpy.data.objects.get(nom)
        if o is None: continue
        bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bm.faces.ensure_lookup_table(); vu=set(); I=[]
        for f in bm.faces:
            if f.index in vu: continue
            pile=[f]; vu.add(f.index); g=[]
            while pile:
                x=pile.pop(); g.append(x)
                for e in x.edges:
                    for y in e.link_faces:
                        if y.index not in vu: vu.add(y.index); pile.append(y)
            I.append(g)
        ouv=[g for g in I if any(len(e.link_faces)==1 for f in g for e in f.edges)]; dehors=0
        for g in ouv:
            vs={v for f in g for v in f.verts}; bo={v for f in g for e in f.edges if len(e.link_faces)==1 for v in e.verts}; c=sum((v.co for v in vs),Vector())/len(vs); b=sum((v.co for v in bo),Vector())/len(bo); N=sum((f.normal*f.calc_area() for f in g),Vector()); dehors+=(N.dot(c-b)>0)
        w=np.array([v.co for v in bm.verts])@VERS.T; R[nom]=(len(I),len(ouv),dehors,len(bm.faces),w.min(0).round(2).tolist(),w.max(0).round(2).tolist()); bm.free()
    return R
N_=coques("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/TBM960_ENSEMBLE.blend")
A_=coques("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/projet/TBM960_ENSEMBLE.blend")
for k in N_: dit(k,"coques / ouvertes / bombees vers la normale / faces","nouveau",N_[k],"ancien",A_.get(k))
dit("FIN CONTACT")

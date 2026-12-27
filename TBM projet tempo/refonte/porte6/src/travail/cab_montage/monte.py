# bl monte.py : retire du modele monte les pieces annoncees remplacees (par distance a leurs surfaces d'origine) et lit les pieces neuves (fige/)
import sys, json, numpy as np; sys.dont_write_bytecode=True
T="H:/TBM 980/TBM 960/TBM projet tempo/"; E=T+"refonte/porte6/src/travail/cab_montage/"
sys.path[:0]=[E+"fige",T+"refonte/avion/src/fuselage"]
import bpy
from mathutils.bvhtree import BVHTree; from mathutils import Vector
import peau as K
from finitions import F
import pieces6_cabine as C
PORTE=("PP_GARNITURE_HAUT","PP_GARNITURE_BAS","PP_ACCOUDOIR","PP_BORDS_EMBRASURE","PP_JOINT_GLACE","PP_PLACARD","PP_VOYANTS","PP_VOYANTS_VERRE","PP_REPERES","PP_BOUCHE_AIR","PP_TIRETTE","PP_PLAQUE_PIED","PP_COUTURES","PP_COUTURE_ACC","PP_LISERE","PP_LEVIER_INT","PP_BOUTON","PP_BAGUE_BOUTON")
MECA=("PP_CAISSON","PP_JOINT_TUBE","PP_FERRURES_PORTE","PP_PENE_AR","PP_PENE_HAUT","PP_PENE_AV","PP_PENE_BAS","PP_CADRE","PP_CADRE_JOINT","PP_HABILLAGE_CLAIR","PP_HABILLAGE_GRIS","PP_SEUIL","PP_GACHES","PP_FERRURES_CADRE","PP_BAGUE_PICOTS","PP_CORDON","PP_CORDON_BAS")
def tris(o):
    me=o.data; me.calc_loop_triangles(); co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)
    M=np.array(o.matrix_world); co=co@M[:3,:3].T+M[:3,3]; co=np.stack([co[:,0],co[:,2],-co[:,1]],1)
    t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); return co[t.reshape(-1,3)]
def lit(f):
    bpy.ops.wm.open_mainfile(filepath=f); return {o.name:tris(o) for o in bpy.data.objects if o.type=="MESH" and len(o.data.polygons)}
A=T+"refonte/assemblage/fus/modules/"
PPm=lit(A+"mod_porte_pilote.blend"); VI=lit(A+"mod_vitrage.blend"); CA=lit(A+"mod_cabine.blend"); CA.update(lit(A+"mod_cabine_parois.blend")); CA.update(lit(A+"mod_cabine_meubles.blend")); CO=lit(T+"cockpit_d/zones/coque/sortie/coque_bas.blend")
CALE=lit(E+"fige/mod_cale_meubles.blend")
r_cab=set(C.RETIRE["cabine_parois"])|set(C.RETIRE["cabine_meubles"]); r_vit=set(C.RETIRE["vitrage"])
meubles_remis=sorted((set(CALE)&set(CA))-r_cab)
# plafond du poste : dehors des courbes plafond_g / plafond_d
P0=CO["COQ_PLAFOND"]; cen=P0.mean(1)/.0254; q=K.vers_carte(cen); q=q[0] if isinstance(q,tuple) else q
dehors=np.zeros(len(cen),bool)
for nom in ("plafond_g","plafond_d"):
    c=K.C(nom); cq=c.q; o=np.argsort(cq[:,1]); a=cq[o,1]; s=cq[o,0]; sg=1 if np.median(s)>0 else -1
    si=np.interp(q[:,1],a,s); dehors|=(q[:,0]*sg>si*sg)
    print("courbe",nom,"a",a.min().round(1),a.max().round(1),"s",s.min().round(1),s.max().round(1))
print("COQ_PLAFOND : tri dehors",dehors.sum(),"gardes",(~dehors).sum(),"a des gardes",q[~dehors,1].min().round(1),q[~dehors,1].max().round(1))
dehors[:]=True      # le plafond du poste est refait en entier (src/poste/coque/sortie/coque_plafond.blend)
print("ANCIENS TRIANGLES",{k:sum(len(d[n]) for n in C.RETIRE[k] if n in d) for k,d in (("cabine_parois",CA),("vitrage",VI),("cabine_meubles",CA))},{n:len(d[n]) for k,d in (("cabine_parois",CA),("vitrage",VI),("cabine_meubles",CA)) for n in C.RETIRE[k] if n in d})
def bvh(L):
    if not L: return None
    V=np.concatenate(L).reshape(-1,3); return BVHTree.FromPolygons(V.tolist(),np.arange(len(V)).reshape(-1,3).tolist())
GR={ "porte":(("PORTES","FUSELAGE"), [PPm[n] for n in PORTE+MECA if n in PPm], [PPm[n] for n in PPm if n not in PORTE+MECA]),
     "coque":(("COCKPIT",), [CO["COQ_PAROI_G"],CO["COQ_PAROI_D"],P0[dehors]], [CO[n] for n in CO if n not in("COQ_PAROI_G","COQ_PAROI_D","COQ_PLAFOND")]+[P0[~dehors]]),
     "cabine":(("CABINE","PORTES","FUSELAGE"), [VI[n] for n in VI if n in r_vit]+[CA[n] for n in CA if n in r_cab or n in meubles_remis], [VI[n] for n in VI if n not in r_vit]+[CA[n] for n in CA if n not in r_cab and n not in meubles_remis])}
print("pieces anciennes absentes :",[n for n in PORTE+MECA if n not in PPm],[n for n in r_vit if n not in VI],[n for n in r_cab if n not in CA])
Z=np.load(E+"avant.npz"); P=Z["P"]; meta=json.loads(str(Z["meta"])); ote=np.zeros(len(P),bool); quoi=np.full(len(P),"",dtype="<U8")
for nom,(mods,ret,gar) in GR.items():
    br,bg=bvh(ret),bvh(gar); V=np.concatenate(ret).reshape(-1,3); lo,hi=V.min(0)-.003,V.max(0)+.003
    for p in meta:
        if p["module"] not in mods: continue
        d0,n=p["deb"],p["n"]; X=P[d0:d0+n]; c=X.mean(1); cand=np.flatnonzero(((c>lo)&(c<hi)).all(1)&~ote[d0:d0+n])
        no,ma=p["noeud"],p["mat"]; mo=p["module"]
        if nom=="porte" and not (mo=="PORTES" and no.startswith(("PORTE_PILOTE","PORTES_MESH","PP_")) or mo=="FUSELAGE" and "PORTES_INT" in ma): continue
        if nom=="coque" and no!="COCKPIT_COQUE": continue
        if nom=="cabine" and not (mo=="CABINE" or mo=="PORTES" and (no.startswith(("ISSUE","VITRE_HUBLOT")) or no=="PORTES_MESH" and "ESCALIER_COFFRE" in ma) or mo=="FUSELAGE" and any(k in ma for k in ("CABINE_PAROIS","HUBLOTS","ETIQUETTES","ESCALIER_COFFRE"))): continue
        thr=.0025
        for i in cand:
            S=np.vstack([c[i],c[i]+(X[i]-c[i])*.9])
            dr=0.
            for s in S:
                h=br.find_nearest(Vector(s),thr)
                if h[0] is None: dr=9; break
                dr=max(dr,h[3])
            if dr>thr: continue
            dg=0.
            for s in S:
                h=bg.find_nearest(Vector(s),.003) if bg else (None,)
                if h[0] is None: dg=9; break
                dg=max(dg,h[3])
            if dg<dr-2e-5: continue
            ote[d0+i]=True; quoi[d0+i]=nom
for p in meta:
    if p["noeud"]=="CABINE_MESH" and p["mat"]=="TBM960_CABINE_PAROIS": ote[p["deb"]:p["deb"]+p["n"]]=True
np.save(E+"ote.npy",ote)
from collections import Counter
tot=Counter(); ret_=Counter()
for p in meta:
    k=(p["module"],p["noeud"],p["mat"]); tot[k]+=p["n"]; ret_[k]+=int(ote[p["deb"]:p["deb"]+p["n"]].sum())
print("retire",ote.sum(),"triangles")
for k in sorted(tot):
    if ret_[k] or k[1]=="COCKPIT_COQUE" or "CABINE_PAROIS" in k[2]: print("   %-9s %-20s %-36s retire %6d / %6d"%(*k,ret_[k],tot[k]))
# controle inverse : part des triangles anciens retrouves dans le modele monte
# couverture : part de chaque piece ancienne a retirer qui est bien retrouvee et otee du modele monte
br=bvh([P[ote]])
def part(T_):
    c=T_.mean(1); return np.mean([br.find_nearest(Vector(x),.0008)[0] is not None for x in c])
def reste_(T_):
    b=bvh([P[~ote]]); c=T_.mean(1); return np.mean([b.find_nearest(Vector(x),.0005)[0] is not None for x in c])
for d,L in ((PPm,PORTE+MECA),(VI,sorted(r_vit)),(CA,sorted(r_cab)),(CO,("COQ_PAROI_G","COQ_PAROI_D"))):
    for n in L:
        if n in d: print("couv %-26s ote %.2f encore present %.2f"%(n,part(d[n]),reste_(d[n])))
for p in meta:          # coupelles des masques refaites par l'equipe poste (132 points)
    if p["noeud"] in ("SIE_023_01","SIE_023_02"): ote[p["deb"]:p["deb"]+p["n"]]=True
np.save(E+"ote.npy",ote)
R=~ote
for p in meta:
    if "CABINE_PAROIS" in p["mat"]:
        x=P[p["deb"]:p["deb"]+p["n"]][R[p["deb"]:p["deb"]+p["n"]]].reshape(-1,3)/.0254
        if len(x): print("reste PAROIS",p["module"],p["noeud"],len(x)//3,"x",x[:,0].min().round(1),x[:,0].max().round(1),"y",x[:,1].min().round(1),x[:,1].max().round(1),"a",x[:,2].min().round(1),x[:,2].max().round(1))
# pieces neuves
NP,NN,NI,KL=[],[],[],[]
def ajoute(o,module,groupe,src):
    me=o.data; me.calc_loop_triangles(); n=len(me.loop_triangles)
    if not n: return
    t=np.zeros(n*3,int); me.loop_triangles.foreach_get("loops",t); t=t.reshape(-1,3); v=np.zeros(len(me.loops),int); me.loops.foreach_get("vertex_index",v)
    co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3); M=np.array(o.matrix_world); co=co@M[:3,:3].T+M[:3,3]
    no=np.zeros(len(me.loops)*3); me.corner_normals.foreach_get("vector",no); no=no.reshape(-1,3)@np.linalg.inv(M[:3,:3]); mi=np.zeros(n,int); me.loop_triangles.foreach_get("material_index",mi)
    sw=lambda a: np.stack([a[...,0],a[...,2],-a[...,1]],-1)
    for i,m in enumerate(me.materials):
        k=mi==i
        if not k.any(): continue
        nm=m.name.split(".")[0]; f=F.get(nm,((.5,.5,.5),.5,0))
        KL.append(dict(nom=o.name.split(".")[0],module=module,groupe=groupe,mat=nm,coul=[float(x) for x in f[0]],rug=float(f[1]),met=float(f[2]),src=src))
        NP.append(sw(co[v[t[k]]])); NN.append(sw(no[t[k]])); NI.append(np.full(k.sum(),len(KL)-1))
def ouvre(f): bpy.ops.wm.open_mainfile(filepath=E+"fige/"+f); return [o for o in bpy.data.objects if o.type=="MESH"]
for o in ouvre("pieces6_porte.blend"):
    if o.name.startswith("ETIQUETTE"): continue
    g=o.get("groupe",o.get("os","?")); ajoute(o,"FUSELAGE" if g=="FUSELAGE" else "PORTES",g,"porte")
for o in ouvre("mecanisme_essai.blend"):
    g=o.get("os",o.get("groupe","?")); ajoute(o,"FUSELAGE" if g=="FUSELAGE" else "PORTES",g,"meca")
for o in ouvre("cabine_essai.blend"): ajoute(o,"CABINE",o.get("os",o.get("groupe","FUSELAGE")),"cabine")
for o in ouvre("mod_cale_meubles.blend"):
    ajoute(o,"CABINE","FUSELAGE","meubles")
bpy.ops.wm.open_mainfile(filepath=T+"refonte/porte6/src/poste/coque/sortie/coque_plafond.blend")
for o in bpy.data.objects:
    if o.type=="MESH" and o.name.startswith("COQ_PLAFOND"): ajoute(o,"COCKPIT","FUSELAGE","coque"); print("plafond du poste neuf :",o.name,len(o.data.polygons),[m.name for m in o.data.materials])
bpy.ops.wm.open_mainfile(filepath=T+"refonte/porte6/src/poste/sieges/sortie/sieges_bas.blend")
for o in bpy.data.objects:
    if o.type=="MESH" and o.name in ("SIE_023_01","SIE_023_02"):
        for m in o.data.materials: m.name="noir_mat"
        ajoute(o,"COCKPIT","FUSELAGE","sieges"); print("coupelle neuve",o.name,len(o.data.polygons))
np.savez(E+"neuf.npz",P=np.concatenate(NP),N=np.concatenate(NN),I=np.concatenate(NI),K=json.dumps(KL))
print("neuf",sum(map(len,NP)),"triangles ; groupes",Counter(k["groupe"] for k in KL)); print("finitions",Counter(k["mat"] for k in KL)); print("meubles cales remis",meubles_remis,"| nouveaux noms de meubles non repris",sorted(set(CALE)-set(CA)))

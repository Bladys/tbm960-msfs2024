import os,sys,glob,re
import numpy as np
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; os.environ["RS_TRAVAIL"]=T+"/raccords/controle_livrees/travail"
sys.path.insert(0,T+"/livree/outils"); import avion as A
P=A.PROJET; NEW=T+"/livree/sortie/Raystudio_N530VX/texture"; OLD=P+"/texture.RAYSTUDIO_N530VX"; NOIR=P+"/texture.NOIR_INTEGRAL"
allm=sorted(set(os.path.basename(f)[:-len("_LOD0.gltf")] for f in glob.glob(A.MODELES+"/*_LOD0.gltf")))
def lot(alb):
    L=A.complet(modules=allm,sans=(),garde=lambda m,n,ma,al: al==alb); return L
def raster(UV,n):
    im=Image.new("I",(n,n),-1); d=ImageDraw.Draw(im)
    for i,t in enumerate((UV*n-.5).tolist()): d.polygon([tuple(p) for p in t],fill=i)
    return np.asarray(im)
for pl in sys.argv[1:]:
    alb="TBM960_%s_ALBD.png"%pl; L=lot(alb)
    print("=====",pl,"triangles",len(L.P),"modules",sorted(set(g["module"][7:] for g in L.groupes)),"UV",L.UV.min().round(3),L.UV.max().round(3))
    for so in ("ALBD","COMP"):
        f="TBM960_%s_%s.png"%(pl,so)
        if not os.path.exists(NEW+"/"+f): continue
        a=np.asarray(Image.open(NEW+"/"+f)).astype(np.int16); b=np.asarray(Image.open(OLD+"/"+f if os.path.exists(OLD+"/"+f) else NOIR+"/"+f)).astype(np.int16)
        n=a.shape[0]; d=(np.abs(a-b).reshape(n,n,-1).max(2)>6)
        if not d.any(): print(" ",so,"inchangee"); continue
        if not (d&(raster(L.UV,n)>=0)).any(): print(" ",so,"rien dans les ilots"); continue
        ids=raster(L.UV,n); I=ids>=0
        J=I.copy()
        for dy in (-1,0,1):
            for dx in (-1,0,1): J&=np.roll(np.roll(I,dy,0),dx,1)
        di=d&J
        print(" ",so,n,"changes dans ilots",int(di.sum()),"(%.2f%%)"%(100*di.sum()/max(I.sum(),1)),"hors ilots",int((d&~I).sum()))
        t=ids[di]; g=L.g[t]
        keys=np.array([ "%s/%s"%(q["module"][7:],q["noeud"]) for q in L.groupes])[g]
        va=a[di].reshape(len(t),-1); vb=b[di].reshape(len(t),-1)
        np.savez_compressed(T+'/raccords/controle_livrees/travail/%s_%s.npz'%(pl,so), idx=np.flatnonzero(di), tri=t, pos=L.P[t].mean(1), va=va, vb=vb, key=keys)
        for k in sorted(set(keys), key=lambda k:-(keys==k).sum())[:14]:
            m=keys==k; c=L.P[t[m]].mean(1)
            print("     %-44s %8d  avant %s -> apres %s   x %.0f..%.0f y %.0f..%.0f a %.0f..%.0f"%(k,m.sum(),np.median(vb[m],0).astype(int),np.median(va[m],0).astype(int),c[:,0].min(),c[:,0].max(),c[:,1].min(),c[:,1].max(),c[:,2].min(),c[:,2].max()))

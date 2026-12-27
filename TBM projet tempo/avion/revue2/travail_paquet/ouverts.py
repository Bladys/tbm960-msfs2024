import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import *
g=G(CMP+"TBM960_Fuselage/model/TBM960_FUSELAGE_LOD0.gltf")
sol=lambda a:-54.0+(-46.26-a)*np.tan(np.radians(.85))
def boite(n,ov):
    P=[g.pts(k,ov) for k in g.desc(g.nom[n])]; P=[p for p in P if len(p)]; return np.vstack(P)/IN
for an,L in(("PORTE_CABINE",["PORTE_CABINE","ESCALIER","RAMPE","RAMPE_BARRE"]),("PORTE_PILOTE",["PORTE_PILOTE","MP_HAUT"]),("PORTE_COFFRE",["PORTE_SOUTE"]),("ISSUE_SECOURS",["ISSUE"]),("TRAPPE_GPU",["GPU_TRAPPE"]),("TRAPPE_OXYGENE",["KARMAN_PORTE_OXY"])):
    for f in(0,.25,.5,.75,1):
        ov=g.anim(an,f)
        for n in L:
            p=boite(n,ov); h=p[:,1]-sol(p[:,2]); k=h.argmin()
            print("%-14s f=%.2f %-16s x[%.1f %.1f] y[%.1f %.1f] a[%.1f %.1f] point le plus bas a %.1f po du sol"%(an,f,n,p[:,0].min(),p[:,0].max(),p[:,1].min(),p[:,1].max(),p[:,2].min(),p[:,2].max(),h.min()))
p=boite("GPU_CABLE",None); h=p[:,1]-sol(p[:,2]); print("GPU_CABLE garde au sol mini %.1f"%h.min(), p[p[:,0].argmax()].round(1))

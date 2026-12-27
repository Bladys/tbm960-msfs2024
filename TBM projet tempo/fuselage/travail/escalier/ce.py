# coupes dans un etat donne : cp(o,e1,e2,cadre,noms,ech,titre,**etat) -> image PIL ; mosaique(liste, sortie, colonnes)
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import coupe, numpy as np, mouvement_fus as MV
from PIL import Image
_L={}
def lot(f="tout.npz"):
    if f not in _L: _L[f]=coupe.charge(f)
    return _L[f]
def seg(o,e1,e2,noms,f="tout.npz",**e):
    M=MV.etat(**e); Z=[]
    for n,g,m,v,t in lot(f):
        if not any(n.startswith(q) for q in noms): continue
        R=M.get(g,np.eye(4)); w=v@R[:3,:3].T+R[:3,3]; s=coupe.segments(w,t,o,e1,e2)
        if len(s): Z.append((n,s))
    return Z
def cp(o,e1,e2,cadre,noms,ech=84,titre="",f="tout.npz",**e):
    coupe.trace(seg(o,e1,e2,noms,f,**e),"vues/_c.png",cadre,ech,titre); return Image.open(coupe.T_+"vues/_c.png").convert("RGB")
def mosaique(I,sortie,col=3):
    w=max(i.size[0] for i in I); h=max(i.size[1] for i in I); n=(len(I)+col-1)//col; o=Image.new("RGB",(w*col+8*(col-1),h*n+8*(n-1)),"white"); [o.paste(im,((k%col)*(w+8),(k//col)*(h+8))) for k,im in enumerate(I)]; o.save(coupe.T_+sortie); print(sortie,o.size)

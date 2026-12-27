# les vues encore trouees : la place est-elle a 4,5 cm de toute face et reliee a l'allee ou au ciel a cette distance ? + image
import json, gc
from libre import *
from zoom import scenes, zoome
R=[o for o in json.load(open("rejoue_apres.json")) if o["px2"]>4]; R.sort(key=lambda o:-o["px2"])
for etat in sorted({o["etat"] for o in R}):
    s=Scene(refg(),ETATS[etat]); occ=grille(s); g=occ
    for it in range(3):
        h=g.copy()
        for ax in range(3):
            for d in (1,-1): h|=np.roll(g,d,ax)
        g=h
    ix=lambda p: np.ravel_multi_index(tuple(np.floor((np.array(p)-LO)/PAS).astype(int)),g.shape); V=inonde(~g,[ix(p) for p in [(0,.3,-4.5),(0,.5,-4),(0,.4,-5.6),(0,.4,-3.6),(-1.5,1.9,-1.0),(1.85,-1.5,-10.9)]])
    for o in R:
        if o["etat"]==etat:
            e=np.array(o["eye"]); X=s.X; d=np.linalg.norm(X.mean(1)-e,axis=1).min(); print(o["quoi"],etat,o["lab"],o["eye"],"px",o["px2"],"ciel",o["ciel2"],"| a 4,5 cm de tout :",not ou(g,e),"| reliee :",ou(V,e),flush=True)
    del V,occ,g; gc.collect()
zoome([(o["etat"],o["eye"],o["look"],o["tan"]) for o in R[:5]],"../reste.png")

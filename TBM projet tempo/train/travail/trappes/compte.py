import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import geo, pieces_train_trappes as T
tri=lambda p: sum(len(f)-2 for f in p.f)
for n in ("porte","lames","latte","joint","ferrure","bielle","fixes","poutre","equerre"): print("CPT %-9s"%n, [tri(getattr(T,n)(c)) for c in (1,-1)])
for n in ("arbre","boulons","patin"): print("CPT %-9s"%n, tri(getattr(T,n)()))
print("CPT vis",tri(T.vis()),"boulon",tri(T.boulon(.36,.17,.1,.1)),"boulon nu",tri(T.boulon(.36,.17)),"mastic",tri(T.mastic(.2)),"six_pans",tri(T.propre(geo.six_pans(.36,.17,fin="inox"))))

import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import re, types
src=open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py",encoding="utf-8").read()
def charge(s): m=types.ModuleType("essai"); exec(compile(s,"essai","exec"),m.__dict__); return m
def tri(p): return sum(len(f)-2 for f in p.f)
def total(m): return sum(tri(d["p"]) for d in m.pieces())
m=charge(src); T0=total(m); print("total",T0,"tuyau D",tri(m.tuyau_droit()),"gaine",tri(m.gaine_orange()),"passe",tri(m.passe_cloison()),"bride",tri(m._bride(m.v_(0,0,0),.4,.5,1)))
V={"tube gris 12>16":(".30, 12, GRIS)",".30, 16, GRIS)"),"flexible 12>16":("[.345, .30]), 12, FLEX","[.345, .30]), 16, FLEX"),"bas flexible 10>14":(".23, 10, FLEX)",".23, 14, FLEX)"),"flexible 12>14":("[.345, .30]), 12, FLEX","[.345, .30]), 14, FLEX")}
for k,(a,b) in V.items():
    assert src.count(a)==1,(k,src.count(a)); print(k,total(charge(src.replace(a,b)))-T0)
i=src.index("def _bride"); print(src[i:i+900]); i=src.index("def _passe_fil"); print(src[i:i+500])

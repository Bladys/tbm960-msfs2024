import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, bmesh, numpy as np, pieces_train_soute as S
def test(n,p):
    me=S.en_maillage(p,"x"); bm=bmesh.new(); bm.from_mesh(me); L=[e for e in bm.edges if len(e.link_faces)!=2]
    print("%-12s %5d faces  %d aretes ouvertes"%(n,len(bm.faces),len(L)), [tuple(round(c/.0254,2) for c in v.co) for e in L[:6] for v in e.verts]); bm.free()
K=S.K
haut=[(75.02, S.y_plaf(-75.02)+.05),(76.8,S.y_plaf(-76.8)+.05),(79.8,-8.85),(90.44,-8.85),(92.15,-10.36)]; bas=[(-a,S.sol(S.XI,a)) for a in S.A_BAS][::-1]
print([ (round(a,2),round(b,3)) for a,b in haut+bas])
test("tole", S.extrusion(haut+bas,-S.EP,0,[],S.KAKI)); T=[S.fente()]
test("tole+fente", S.extrusion(haut+bas,-S.EP,0,[S.rentre(t,-.045) for t in T],S.KAKI))
test("paroi1",S.paroi(1)); test("paroi-1",S.paroi(-1)); test("plafond",S.plafond()); test("arriere",S.paroi_arriere())

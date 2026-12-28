import sys, io, contextlib, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage","refonte/retours_copie8/prise"]
with contextlib.redirect_stdout(io.StringIO()): import tri_pli as T
from tri_pli import cherche, wf
e,x0,y0=np.load("refonte/retours_copie8/prise/trace.npz")["T"]; k=1171/909*e; f=lambda q:np.array((x0+q[0]*k,y0+q[1]*k))
L=dict(rouge_gauche=[(383,357),(398,430),(405,560),(425,650),(450,790),(478,920)],rouge_haut=[(383,357),(470,335),(556,305)],rouge_droite=[(556,305),(560,450),(575,600),(583,660),(612,760),(642,880)],rouge_bas=[(478,920),(560,902),(642,880)],
 rampe_haut=[(235,118),(310,118),(450,150),(555,190),(625,210)],rampe_gauche=[(235,118),(253,205),(310,295),(367,403)],pan_haut=[(538,332),(617,235)],pan_droite=[(625,192),(655,330),(672,500),(688,680),(697,800),(725,895)],pan_bas=[(640,888),(725,895)],fente_glace=[(273,268),(272,465),(290,560),(302,660),(320,730),(338,778)],levre_bas=[(380,788),(395,795),(435,902)])
H=(0,8,16,20)
for n,P in L.items():
    print(n)
    for q in P: print("   px %.0f %.0f "%tuple(f(q)),"  ".join("h%2d t%5.0f d%5.1f"%(h,*cherche(wf,f(q),h,(40,30))) for h in H))

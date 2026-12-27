import sys,bpy,copy
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/capot_dehors/src"); sys.dont_write_bytecode=True
import pieces_capot as PC
A0=copy.deepcopy(PC.AXE_ECH[-1]); H0=copy.deepcopy(PC.HAUT_ECH[-1]); L0=copy.deepcopy(PC.LARG_ECH[-1]); print("VAR axe",A0[:8])
S={14.2:14.86,15.85:14.30,17.42:14.20,18.95:14.47}
def var(ds,dh,dl):
    PC.AXE_ECH[-1]=[(x,S.get(x,s) if ds else s,y) for x,s,y in A0]; PC.HAUT_ECH[-1]=(H0[0],[h+(dh if 2<=i<=5 else 0) for i,h in enumerate(H0[1])]); PC.LARG_ECH[-1]=(L0[0],[h+(dl if 3<=i<=4 else 0) for i,h in enumerate(L0[1])])
    o=PC.echappement(-1); e={}
    for p in o.data.polygons:
        for k in p.edge_keys: e[k]=e.get(k,0)+1
    print("VAR",ds,dh,dl,"faces",len(o.data.polygons),"aretes ouvertes",sum(1 for v in e.values() if v!=2),flush=True); bpy.data.objects.remove(o)
for v in ((0,0,0),(1,0,0),(1,-.02,0),(0,-.03,0),(1,0,-.03),(0,0,-.04),(1,-.04,-.04)): var(*v)

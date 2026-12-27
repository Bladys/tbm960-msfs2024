import sys, numpy as np, importlib
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/src")
src=open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/src/cotes_train.py",encoding="utf-8").read()
def essai(u,v):
    import re, types
    i=src.index("BIELLE_PORTE = "); j=src.index("\n",i); L=src[i:j]; print("ligne :",L[:260]) if u is None else None
    if u is None: t=src
    else:
        g={}; exec(L.split("#")[0],g); b=dict(g["BIELLE_PORTE"]); b[-1]=dict(b[-1]); b[-1].update(u=u,v=v); t=src[:i]+"BIELLE_PORTE = "+repr(b)+src[j:]
    m=types.ModuleType("K2"); m.__file__="x"; exec(compile(t,"K2","exec"),m.__dict__); return m
def angle(M): return float(np.degrees(np.arccos(np.clip((np.trace(M[:3,:3])-1)/2,-1,1))))
for u,v in ((None,None),(2.3,1.05),(2.05,1.05),(1.8,1.05),(2.05,1.3)):
    try:
        m=essai(u,v); S=[1,.9,.75,.6,.5,.4,.3,.22,.15,.11,.08,.06,.04,.02,0]; print(u,v,"repos",{k:round(float(q),1) for k,q in m._REPOS.items()},"angles D",[round(angle(m.etat(s,None,0,0)["PORTE_D"]),1) for s in S],"G",[round(angle(m.etat(s,None,0,0)["PORTE_G"]),1) for s in S][-6:])
    except Exception as e: print(u,v,"ECHEC",repr(e)[:200])

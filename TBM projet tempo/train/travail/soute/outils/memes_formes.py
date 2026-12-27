# compare deux versions du module, sommet par sommet : memes_formes.py <ancien.py>
import sys, importlib.util, numpy as np
sys.dont_write_bytecode=True; R="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"; sys.path.insert(0,R)
def charge(f,n):
    sp=importlib.util.spec_from_file_location(n,f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
a=sys.argv[sys.argv.index("--")+1:]; A=charge(a[0],"ancien").pieces(); B=charge(R+"/pieces_train_soute.py","nouveau").pieces()
for x,y in zip(A,B):
    va,vb=np.array(x["p"].v),np.array(y["p"].v); print("%-24s %5d %5d"%(y["nom"],len(va),len(vb)), "ecart max %.6f"%np.abs(va-vb).max() if va.shape==vb.shape else "FORME CHANGEE", "" if len(x["p"].f)==len(y["p"].f) else "faces changees")

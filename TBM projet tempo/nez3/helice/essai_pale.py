# compare vrillage / epaisseur avant et apres
import sys, importlib.util, numpy as np, math
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/"
def charge(p,n):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
A=charge(W+"base/cotes.py","a") if __import__("os").path.exists(W+"base/cotes.py") else charge(W+"base/src/cotes.py","a"); B=charge(W+"helice/src/cotes.py","b")
print("K",A._K,B._K,"R_POINTE",A.R_POINTE)
print("   R   | drawn LE  TE  | base: maxX minX ep vr | new: maxX minX ep vr")
for r in (7.5,8,8.5,9,9.5,10,10.5,11,11.5,12,12.5,13,14,15,16,17,18,19,20,22,25,30):
    xa,xf=A.bords(r); o=[]
    for C in (A,B):
        ex,i=C.section(r,64); P=np.vstack([ex,i]); d=math.radians(float(C.vrillage(r)))
        yy=-P[:,0]*math.sin(d)+P[:,1]*math.cos(d); o+=[P[:,0].max(),P[:,0].min(),yy.max()-yy.min(),float(C.vrillage(r))]
    print("%5.1f | %6.3f %6.3f | %6.3f %6.3f %5.2f %5.1f | %6.3f %6.3f %5.2f %5.1f | ep %+.0f %%"%(r,xa,xf,*o,100*(o[6]/o[2]-1)))

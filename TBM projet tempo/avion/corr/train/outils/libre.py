import numpy as np, math
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/train/"
Z=np.load(D+"essai/balaye.npz")
mob=[n for n in Z.files if n in ("PALE_86DB01B_1","PIED_1","CONTREPOIDS_1")]
P=np.vstack([Z[n] for n in mob]); f=Z["FAISCEAUX_DEGIVRAGE"]
def pol(P): return np.hypot(P[:,0],P[:,1]),(np.degrees(np.arctan2(P[:,1],P[:,0]))-90+180)%360-180,P[:,2]
R,t,a=pol(P)
print("pale, pied, contrepoids : angle le plus grand vu du plan de la pale, par R et a (cote + puis cote -)")
for s in (1,-1):
    for r0 in np.arange(5,9.2,.5):
        L=[]
        for a0 in np.arange(-3,5,.5):
            m=(R>=r0)&(R<r0+.5)&(a>=a0)&(a<a0+.5); L.append("%6.1f"%((s*t[m]).max() if m.any() else -99))
        print(s,"R%.1f"%r0,*L)
print("faisceaux (toutes les pales) : angle modulo 72 autour du plan median, R>6.3")
r,tt,aa=pol(f); q=(tt+180)%72; m=r>6.3
for a0 in np.arange(-3,2,.5):
    k=m&(aa>=a0)&(aa<a0+.5)
    if k.any():
        h,_=np.histogram(q[k],bins=np.arange(0,73,6)); print("a%.1f"%a0,"R %.2f-%.2f"%(r[k].min(),r[k].max()),h)
for n in ("BOULONS_430","MOYEU_AV_295","MOYEU_AR_295","ENTRETOISES","CLOISON_AR","BAGUE_DEGIVRAGE"):
    r,tt,aa=pol(Z[n]); d=(tt+36+180)%72-36   # 0 = plan de pale ? 
    d=((tt+36)%72)-36
    # d : angle au plan de pale le plus proche ; plan median a +-36
    L=[]
    for a0 in np.arange(-4.5,3.5,.5):
        k=(aa>=a0)&(aa<a0+.5)&(np.abs(d)>28); L.append("%5.2f"%(r[k].max() if k.any() else 0))
    print(n,"R maxi pres du plan median, a de -4,5 a 3",*L)

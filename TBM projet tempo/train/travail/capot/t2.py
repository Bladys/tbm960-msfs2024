from base import *
import cotes_moteur as KM
c=Cam.lit("n961")
def flanc(s,y):   # x du flanc droit a (s,y)
    Q=np.array(C.section(s,240)); m=(Q[:,0]<0); Q=Q[m]; Q=Q[np.argsort(Q[:,1])]; return float(np.interp(y,Q[:,1],Q[:,0]))
print([ (s, [round(flanc(s,y),2) for y in (0,-5,-10,-15,-18,-20,-22)]) for s in (31.5,36,50,60,73)])
# ligne du joint avant (image) lue sur z14 : (affiche x,y) -> image
def im(X,Y): return (4500+X*.7895, 1850+(Y-612)*.7895)
for X,Y in ((322,700),(318,850),(318,1000),(322,1110),(335,1210)):
    m=im(X,Y); a=-37.0
    for _ in range(20):
        p=c.plan(m,0,flanc(-3.85-a,max(min(p_y,3) if '_p' in dir() else -5,-23)) if False else -21.5); a=p[2]
    # iteration sur x du flanc
    x=-21.5
    for _ in range(12): p=c.plan(m,0,x); x=flanc(np.clip(-3.85-p[2],24,73.4), p[1]) if -23.5<p[1]<8 else x
    print("joint avant", np.round(m,1), p, "s=%.2f"%(-3.85-p[2]))
def im1(X,Y): return (4080+X*720/1900, 2300+Y*720/1900)
for n,X,Y in (("vis joint bas av",1855,85),("vis joint bas ar",1810,85),("bord goulotte haut",1570,140),("goulotte bas",1510,182),("ouie1 ?",1200,140),("ouie2",1040,140),("ouie3",860,150)):
    m=im1(X,Y); print(n, np.round(m,1), c.plan(m,0,-11.5), c.plan(m,0,-15.0))

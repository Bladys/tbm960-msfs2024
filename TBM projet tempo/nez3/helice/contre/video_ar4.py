from video_ar import *
v=np.load("cam_ar_0.npy"); p,b=v[:7],v[7]
def surf(r,q):
    ex,inn=K.section(r,80); a=ex[0]; f=(ex[-1]+inn[-1])/2; c=np.hypot(*(f-a)); u=(f-a)/c; s=(inn-a)@u; o=np.argsort(s); return np.array([np.interp(q,s[o],inn[o,0]),np.interp(q,s[o],inn[o,1])]),c
def inv(P):
    best=None
    for r0,q0 in ((22,2),(15,2),(29,5),(19,3)):
        g=least_squares(lambda w: proj(p,monde(surf(w[0],w[1])[0][None],w[0],b))[0]-P,[r0,q0])
        if best is None or g.cost<best.cost: best=g
    r,q=best.x; return "R%.2f q%.2f (%.0f%%)%s"%(r,q,100*q/surf(r,q)[1],"" if best.cost<.1 else " residu %.1f"%np.sqrt(2*best.cost))
G={"bout du caoutchouc, du BA au coin":[(312,720),(330,717),(350,715),(370,712.5),(380,711)],
"bord du caoutchouc":[(270,270),(276.3,305),(282,342.5),(288.8,380),(295,412.5),(302.5,450),(311.3,485),(322.5,522.5),(328.3,550),(340,586.7),(356.7,630),(376.7,673.3),(382.7,700)],
"bord du film":[(282.5,235),(297.5,292.5),(310,350),(325,405),(340,460),(357.5,515),(360,556.7),(380,603.3),(395,650),(400,680)],"bout du film":[(335,734),(366.7,726.7),(400,718.3),(411.7,715)],
"zone chauffante, bord":[(257.5,355),(260,380),(262.5,425),(275,480),(290,530),(300,553),(316.7,596.7),(333.3,646.7)],"zone chauffante, bout":[(336.7,666.7),(316.7,676.7)],
"nervures (haut, bas de la zone)":[(230,345),(300,672)],"trait jaune":[(570,931.7),(615,908.3)]}
for k,L in G.items(): print(k); print("   "+" | ".join(inv(np.array(P,float)) for P in L))

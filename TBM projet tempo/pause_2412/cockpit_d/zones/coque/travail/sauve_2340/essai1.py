from noyau import *
import lit_photo as LP
x=np.array([0,3,6,9,11,12,12.8,13.4]); 
for af in (-128.8,-129.4):
    a=af-.01798*x*x; print("avant du bloc a'=",af,"y bloc",np.round(29.95-.00883*x*x,2)); 
    for d in (-1.6,-2.0,-2.3,-2.8): print("   garniture d=%.1f"%d, np.round(y_peau(x,a,d),2))
for a in (-131.6,-134,-136,-140,-145,-150,-155,-160):
    xe=float(np.interp(a,[-160,-150,-140,-135.7,-131.5],[10.6,11.4,12.5,12.8,13.2])); ap=a+.01798*xe*xe
    print("bord lateral a",a,"x",xe,"plafond y %.2f"%(32.45-.0081*xe*xe-.81*max(0,(ap+136.5)/3.67)**2),"garniture d=-2.3 y %.2f  d=-2.8 y %.2f"%(y_peau(xe,a,-2.3),y_peau(xe,a,-2.8)))
# montant central
e=3.125; uv=[(800*e,150*e),(800*e,165*e),(800*e,320*e),(800*e,390*e)]
for d in (-2.2,-2.4,-2.6): print("montant d",d,LP.surf("D",uv,d).round(2).tolist())
uv=[(757*e,155*e),(845*e,155*e),(775*e,315*e),(825*e,315*e),(781*e,360*e),(818*e,360*e)]; print("largeurs",LP.surf("D",uv,-2.4).round(2).tolist())
print("bas montant",LP.surf("D",[(800*e,388*e)],-2.4).round(2).tolist(), "peau axe", [(a,round(float(peau(0,a,0)[1]),2)) for a in (-96,-100,-105,-110,-115,-120,-122,-125,-130,-135)])
# lignes du flanc droit sur la photo D : bord clair/beige
P=LP.surf("D",[(1210*e,697*e),(1300*e,725*e),(1400*e,757*e),(1500*e,790*e),(1595*e,822*e)],-2.3); print("limite clair/beige droite", P.round(2).tolist())

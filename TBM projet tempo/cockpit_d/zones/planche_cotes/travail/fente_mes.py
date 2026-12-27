import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("frein_mes.py",encoding="utf-8").read().split("P0=O.H_de")[0].replace("[-330,-255,-255,-330.]","[-235,-165,-165,-235.]").replace("[-75,-75,5,5.]","[-80,-80,-5,-5.]"))
S=1.182
def P(u,v,n): return (O.proj(O.C["E"],O.Pinv(O.H_de("bas",np.atleast_1d(np.array(u,float)),np.atleast_1d(np.array(v,float)),n)))-(x0,y0))*e
print("e",e, "modele a v -20 : bords", [P(-212.4+s*2.8,-20,n).round(0).tolist() for s in (-1,1) for n in (1.6,0.0)])
inv=lambda X,Y,n: least_squares(lambda w:P(w[0],w[1],n)[0]-(X*S,Y*S),[-212,-20]).x
for n in (0.0,1.6):
    for y,g,d in ((160,320,395),(200,331,405),(240,340,412),(280,349,421)): a,b=inv(g,y,n),inv(d,y,n); print("n %.1f ligne %d : bord g u %.2f v %.1f, bord d u %.2f, largeur %.2f, centre %.2f"%(n,y,a[0],a[1],b[0],b[0]-a[0],(a[0]+b[0])/2))
# bas de la fente (extremite) : ou commence le fond noir sous le bras ; bras : haut et bas contre la tole

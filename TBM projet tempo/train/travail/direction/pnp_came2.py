import sys; sys.path.insert(0,r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction")
from pnp_came import *
T=np.linspace(0,2*math.pi,721)
def arc(p,f,r,sens):                         # extremum vertical du cercle r du dessous, moitie arriere (Z<0)
    a=T[(T>math.pi*1.15)&(T<math.pi*1.85)]; q=proj(p,f,np.c_[r*np.cos(a),0*a,r*np.sin(a)]); return q[:,1].max() if sens>0 else q[:,1].min()
def ligne(p,f,z,x0,x1,xs):                   # y image de la droite Z=z du dessous aux abscisses xs
    q=proj(p,f,[(x0,0,z),(x1,0,z)]); return q[0,1]+(np.array(xs)-q[0,0])*(q[1,1]-q[0,1])/(q[1,0]-q[0,0])
def res(v,f=None):
    f=v[0] if f is None else f; a,b=v[1:7],v[7:13]; r=[]
    for p,V in ((a,V10),(b,V11)): r+=list((proj(p,f,np.array([H[i] for i in V]))-np.array(list(V.values()))).ravel()/.4)
    r+=[(arc(a,f,2.12,1)-408.7)/.8,(arc(a,f,1.33,1)-389.6)/.8,(arc(b,f,2.12,-1)-345.8)/.8,(arc(b,f,1.33,-1)-358.8)/.8]
    r+=list((ligne(a,f,-.50,-4,-2.6,(110,150,200))-np.array([373,372.8,372.8]))/1.0)+list((ligne(a,f,-.50,2.6,4,(680,730,780))-np.array([378.6,378.4,378]))/1.0)
    r+=list((ligne(b,f,-.50,4,2.6,(140,200,250))-np.array([367.5,366.8,365.8]))/1.0)+list((ligne(b,f,-.50,-2.6,-4,(700,750,810))-np.array([368.8,368.8,368.4]))/1.0)
    return np.array(r)
s=None
for f0 in (900,1200,1500):
    a,b=cale(V10,10,f0)[0],cale(V11,11,f0)[0]; q=least_squares(res,np.r_[f0,a,b],x_scale=np.r_[100,np.ones(12)*.1],loss="soft_l1",max_nfev=3000)
    print("depart",f0,"-> f %.0f cout %.2f"%(q.x[0],q.cost)); s=q if s is None or q.cost<s.cost else s
f,pa,pb=s.x[0],s.x[1:7],s.x[7:13]; print("residus",res(s.x)); 
for n,p in (("10",pa),("11",pb)):
    R=Rq(p[:3]); o=-R.T@p[3:6]; print("camera",n,"position (X,Y,Z)",o,"elevation vers le dessous",math.degrees(math.asin(-o[1]/np.linalg.norm(o))))
for z in (-.45,-.5,-.55):
    print("Z",z,"epaisseur a gauche/droite",coupe(pa,f,(100,398.5),2,z)[:2],coupe(pa,f,(100,373),2,z)[:2],coupe(pa,f,(700,403),2,z)[:2],coupe(pa,f,(700,378.5),2,z)[:2])
z=-.5
for n,uv in dict(trou_mX=(34,297.5),pointe_mX=(33,274.5),ext_haut=(12,290),ext_bas=(17,395),int_haut=(57,290),int_mi=(70,330),int_bas=(80,358),conge=(92,372),trou_pX=(883,299),pointe_pX=(880,277),int_haut_pX=(861,300),int_bas_pX=(834,358),ext_pX=(901,350),bout_bras_pX=(906,400)).items(): print("  vue10 face ar",n,coupe(pa,f,uv,2,z)[:2])
g=coupe(pb,f,(75,360),1,0); h=coupe(pb,f,(870,355.5),1,0); print("pied face avant : +X",g,"-X",h)
for n,uv,zz in (("trou +X",(61,304.5),g[2]),("pointe +X",(61,281),g[2]),("ext +X haut",(40,300),g[2]),("ext +X bas",(45,390),g[2]),("int haut",(86,310),g[2]),("int bas",(103,358),g[2]),("trou -X",(889,300),h[2]),("pointe -X",(885,277.5),h[2]),("ext -X",(906,350),h[2]),("int haut -X",(862,300),h[2]),("int bas -X",(847,354),h[2])): print("  vue11 face av",n,coupe(pb,f,uv,2,zz)[:2])
print("bord avant bras, dessous :",[coupe(pb,f,q,1,0)[[0,2]].round(3).tolist() for q in ((52,378),(70,384.5),(100,389),(140,391.5),(200,391),(260,389),(300,388.5),(326,391),(345,389),(720,389),(760,388),(800,391),(840,389),(870,382),(898,371))])
print("bord avant, dessus (z=-.28):",[coupe(pb,f,q,1,.28)[[0,2]].round(3).tolist() for q in ((52,404),(100,416.5),(140,420),(200,419),(260,415.5),(326,418),(720,416),(760,416),(800,419),(840,414),(870,409),(898,402))])
np.savez(r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/pnp_came.npz",f=f,pa=pa,pb=pb)

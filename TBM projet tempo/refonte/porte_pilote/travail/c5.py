exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
B=json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/sortie/bord_porte.json")); A=np.array(B["arete"]); pv=np.array(B["vers_la_porte"]); nv=np.array(B["normale"]); pa=np.array(B["prof_arete"]); r=REL(A); s=LS[((r[:2].T[:,None]-CF)**2).sum(2).argmin(1)]
n=np.array([.77,.62,.16]); n=n/np.linalg.norm(n)
# visibilite des arcs depuis l'oeil : marche le long des rayons
f=lambda P: np.minimum(f_haut(P,1),np.minimum(f_bas(P,1),f_acc(P,1)))
def cache(E,Q):
    c=0
    for q in Q:
        d=q-E; L=np.linalg.norm(d); t=np.arange(max(0,L-7),L-.06,.03); g=f(E+t[:,None]*(d/L)); c+=(g<-.002).any()
    return c/len(Q)
def arc(A,dy=0,da=0,n=14):
    P=[]
    for t in np.linspace(A["t"][0],A["t"][1],n):
        for rr in np.linspace(*A["r"],4):
            a,y=A["c"][0]+da+rr*math.cos(t*RAD),A["c"][1]+dy+rr*math.sin(t*RAD); P.append(pose_sur(f_bas,(19.0,y,a),(1.0,0,0))[0]-[.012,0,0])
    return np.array(P)
E1=[np.array(e,float) for e in ((11.4,25.2,-135),(12.76,21.94,-142.34),(11.4,27,-138),(11.4,23,-132),(13,22,-130))]
f=lambda P: np.minimum(f_haut(P,1),np.minimum(f_bas(P,1),f_acc(P,1)))
for dy in (0,-.2,-.35,-.5,-.65,-.8):
    for da in (0,-.5,-.9):
        Q=arc(DE.ARC_PULL,dy,da,10); print(dy,da,[round(float(cache(e,Q)),2) for e in E1],"y max %.2f x %.2f-%.2f"%(Q[:,1].max(),Q[:,0].min(),Q[:,0].max()))

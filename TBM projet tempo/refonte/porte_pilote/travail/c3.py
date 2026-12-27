exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
B=json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/sortie/bord_porte.json")); A=np.array(B["arete"]); pv=np.array(B["vers_la_porte"]); nv=np.array(B["normale"]); pa=np.array(B["prof_arete"]); r=REL(A); s=LS[((r[:2].T[:,None]-CF)**2).sum(2).argmin(1)]
r2=REL(A+.5*pv)
for i in range(0,len(A),28): print("y %.2f s %.2f  pente dd/de le long de p : %.3f  p.n %.3f"%(A[i,1],s[i],(r2[2,i]-r[2,i])/(r2[3,i]-r[3,i]),pv[i]@nv[i]))
n=np.array([.77,.62,.16]); n=n/np.linalg.norm(n)
for nom,M in (("haut",rep_sur(f_haut,np.array([18.47,24.48,-131.72])-3*n,n)),("av",rep_sur(f_haut,(17.0,16.2,-121.2),(1.0,0,0)))):
    q=M[:3,3]; rr=REL(q[None])[:,0]; print(nom,q,"s %.2f e %.2f d %.2f w %.2f n"%(abs_ex(q),rr[3],rr[2],rr[4]),M[:3,2])
q=K.de_points(K.point(au([S_VOY[0]],S_VOY[1])[0],-3.0)); o=K.point(q,-5.2)[0]; M=rep_sur(f_haut,o,K.normale(q)[0]); print("ar",M[:3,3],M[:3,2])
M=rep_sur(f_bas,(20.0,5.0,-136.1),(1.0,0,0)); print("lev",M[:3,3],M[:3,2])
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
for nom,A_ in (("PULL",DE.ARC_PULL),("HOLD",DE.ARC_HOLD)):
    Q=arc(A_); print(nom,[round(cache(e,Q),2) for e in E1], "x de %.2f a %.2f"%(Q[:,0].min(),Q[:,0].max()))

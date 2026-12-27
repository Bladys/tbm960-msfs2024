from p4 import *
GROUPES=[(3,'A',LE3),(3,'F',TE3),(2,'A',LE2),(2,'F',TE2),(4,'A',LE4),(4,'F',TE4)]
def res(v,rmin=20.0,detail=False,tw=np.zeros(7),pb=0.05,pp=0.2,pv=1.0,ps=1.0,k1=False,ep=1.0):
    V=cam4(v[:7]); th,b=v[7],v[8]; out=[]; det={}
    for (k,c),uv in BOUTS.items(): out.append((pr(V,pale(th+72*k,b,TE0[-1:]))[0]-uv)*(pb if k!=3 else .5))
    out.append((pr(V,[0,0,A_P])[0]-POINTE)*pp)
    aa=angles_vis(th); P=pr(V,[[9.87*np.cos(np.radians(t)),9.87*np.sin(np.radians(t)),-3.8] for t in aa])
    for u in VIS: e=P-np.array(u); i=(e**2).sum(1).argmin(); out.append(e[i]*pv)
    out.append(dist(np.array(SIL_H),cone_sil(V,True))[0]*ps); out.append(dist(np.array(SIL_B),cone_sil(V,False))[0]*ps)
    t=np.linspace(0,2*np.pi,721); out.append(dist(np.array(BORD),pr(V,np.stack([9.86*np.cos(t),9.86*np.sin(t),0*t-4.35],1)))[0]*.7)
    for k,c,pts in GROUPES:
        A,F=silh4(V,k,th,b,tw,ep); R=rayons(V,k,th,pts); e=dist(np.asarray(pts,float),A if c=='A' else F)[0]; det[k,c]=(R,e); out.append(np.where(R>rmin,e,0)*.7)
    out.append([(v[8]-85.3)/1.0, (v[6]-3036)/300])
    return (np.concatenate(out),det,V) if detail else np.concatenate(out)
def cherche(**kw):
    best=None
    for az in (30,40,50):
        for th in (70,85,100,115,130):
            for el in (-15,-5):
                v0=np.array([az,el,170,0,300,170,3036,th,85.3])
                try: s=least_squares(res,v0,kwargs=kw,loss='soft_l1',f_scale=2,x_scale=[5,5,20,5,20,20,300,5,3],max_nfev=150)
                except Exception as e: continue
                if best is None or s.cost<best.cost: best=s
    return best
def affiche(v,**kw):
    r,det,V=res(v,detail=True,**kw); pxin=V['f']/np.linalg.norm(V['o'])
    print('v',np.round(v,2),'px/in %.2f'%pxin); print(' bouts',np.round(r[:8],1),'pointe',np.round(r[8:10],1)); print(' vis',np.round(r[10:26],1)); print(' sil',np.round(r[26:38],1),'bord',np.round(r[38:45],1))
    for q,(R,e) in det.items(): i=np.argsort(R); print('  ',q,' '.join('%.1f:%+.2f'%(R[j],e[j]/pxin) for j in i))

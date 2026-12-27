import sys; sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils')
from roue_parker import *
E=99.3/9.76; Z=np.sqrt(2)*E     # pt par pouce (diametre de jante 9,76 po) ; pt rectifies par pouce axial
def petits(p,box,u0,Rmin=.8,Rmax=5.5,arcmin=3.):
    out=[]
    for c in chaines(segments(p,box)):
        if len(c)<5: continue
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
        if s[-1]<arcmin: continue
        t=np.linspace(0,s[-1],max(14,int(s[-1]/.4))); P=np.c_[np.interp(t,s,c[:,0]),np.interp(t,s,c[:,1])]
        u,v=redresse(P); a,b,r,e=cercle(u,v)
        if not(Rmin<r<Rmax) or e>.10: continue
        ang=np.unwrap(np.arctan2(v-b,u-a)); tour=abs(ang[-1]-ang[0])
        if tour<4.2: continue
        out.append((r,a-u0,b,e,np.degrees(tour)))
    return out
if __name__=='__main__':
    print('echelle %.3f pt/po'%E)
    for nom,box,u0 in (('40-489 exterieure',(695,620,912,860),443.6),('40-489 interieure',(350,832,560,1070),443.6),('40-434 exterieure',(655,265,865,505),304.2),('40-434 interieure',(345,455,555,695),304.2)):
        o=petits(264,box,u0); o.sort(key=lambda q:(round(q[2]),q[1])); print('==',nom)
        for r,a,b,e,t in o: print('   R %.2f pt = dia %.3f po | u %.2f pt = %.3f po | v %.2f | ecart %.3f tour %.0f'%(r,2*r/E,a,a/E,b,e,t))

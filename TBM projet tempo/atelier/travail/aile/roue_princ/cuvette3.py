import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from cuvette2 import *
print('s',np.round(s,2))
for nom,(s0,quoi,a1) in dict(sombre2=(sR(4.21),'min',304),clair2=(sR(4.44),'max',300),sombre1=(sR(4.60),'min',285)).items():
    P=np.vstack([suit(200,150,s0,0,quoi,.07)[::-1],suit(202,a1,s0,0,quoi,.07)]); print(nom,' '.join('%d:%.2f'%(a,x) for a,x in P[::4,:2]))
    for lo,hi in ((150,a1),(180,a1),(150,260),(230,a1)): m=(P[:,0]>=lo)&(P[:,0]<=hi); cale(P[m],'%s %d-%d'%(nom,lo,hi))
    for a in (160,180,200,220,240,260,280,300):
        j=int(np.argmin(np.abs(P[:,0]-a))); print('   angle %d : r pour d = 0,.1,.2,.3,.4,.5,.6 :'%P[j,0],np.array([np.hypot(*au(P[j,2],P[j,3],dd)) for dd in (0,.1,.2,.3,.4,.5,.6)]))

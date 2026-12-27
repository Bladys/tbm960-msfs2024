import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from cuvette2 import *
gy=np.gradient(gaussian_filter(G,(3,3)),axis=0)
def bord(a0,a1,s0,signe=-1,bande=.12):
    out=[]; x=s0
    for a in np.arange(a0,a1,2 if a1>a0 else -2):
        c=signe*gy[:,int(a-60)]; i0,i1=int((x-bande)*100),int((x+bande)*100); k=i0+int(np.argmax(c[i0:i1]))
        if k in (i0,i1-1): k=int(x*100)
        x=.6*x+.4*k/100; out.append((a,k/100,*pix(R[k],D[k],a)))
    return np.array(out)
P=np.vstack([bord(200,154,1.66)[::-1],bord(202,300,1.66)]); print(' '.join('%d:%.2f'%(a,x) for a,x in P[::4,:2]))
for lo,hi in ((154,300),(154,260),(230,300),(154,285)): m=(P[:,0]>=lo)&(P[:,0]<=hi); cale(P[m],'fin de la bande claire %d-%d'%(lo,hi))
for a in (160,180,200,220,240,260,280,298):
    j=int(np.argmin(np.abs(P[:,0]-a))); print('   angle %d : r pour d = .4 a 1.2 :'%P[j,0],np.array([np.hypot(*au(P[j,2],P[j,3],dd)) for dd in (.4,.5,.6,.7,.8,.9,1.0,1.1,1.2)]))
# creux leger entre clair 3a et 3b (s ~1.35-1.4) vers 180
for nom,(s0,quoi,a0,a1) in dict(clair3=(1.49,'max',160,224),clair3bas=(1.20,'max',236,300)).items():
    P=suit(a0,a1,s0,0,quoi,.08); print(nom,' '.join('%d:%.2f'%(a,x) for a,x in P[::4,:2])); cale(P,nom)
    for a in np.linspace(a0,a1-2,5):
        j=int(np.argmin(np.abs(P[:,0]-a))); print('   angle %d : r pour d = .2 a .9 :'%P[j,0],np.array([np.hypot(*au(P[j,2],P[j,3],dd)) for dd in (.2,.3,.4,.5,.6,.7,.8,.9)]))
# noircissement le long d'une ligne : profils a 190, 215, 250 et 275 degres
for a in (140,190,215,235,250,275,290): c=g[:,a-60]; print(a,' '.join('%.1f:%d'%(k/100,c[k]) for k in range(30,290,10)))

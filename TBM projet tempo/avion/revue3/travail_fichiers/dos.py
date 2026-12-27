# usage : dos.py <groupe> ; groupes : dehors_ferme dehors_ouvert dedans dedans_ouvert
import sys
from faces import *
grp=sys.argv[1]
IN=.0254
c0=np.array([0,4,-200.])
import itertools
def vues(grp):
    if grp.startswith('dehors'):
        for k,(az,el) in enumerate([(90,5),(90,45),(90,-40),(-90,5),(-90,45),(-90,-40),(20,8),(-20,-12),(160,10),(-160,-15),(0,80),(0,-80)]):
            a,e=np.radians(az),np.radians(el);d=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)])
            haut=(0,1,0) if abs(el)<70 else (1,0,0)
            yield 'az%d_el%d'%(az,el),(c0+d*560),c0,46,1700,900,haut
        # gros plans du nez
        for k,(az,el) in enumerate([(60,10),(-60,10),(60,-35),(-60,-35)]):
            a,e=np.radians(az),np.radians(el);d=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]);c=np.array([0,-5,-40.])
            yield 'nez_az%d_el%d'%(az,el),(c+d*170),c,42,1500,900,(0,1,0)
        for k,(az,el) in enumerate([(90,25),(-90,25),(150,35),(-150,-20)]):
            a,e=np.radians(az),np.radians(el);d=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]);c=np.array([0,40,-365.])
            yield 'queue_az%d_el%d'%(az,el),(c+d*190),c,46,1500,900,(0,1,0)
    else:
        P=dict(pilote=(12,24,-140),copilote=(-12,24,-140),milieu=(0,20,-175),arriere=(0,18,-235),fond=(0,14,-262))
        for n,p in P.items():
            for nm,d in dict(av=(0,-.15,1),ar=(0,-.15,-1),g=(1,-.1,0),d=(-1,-.1,0),bas_av=(0,-.8,.6),bas_ar=(0,-.8,-.6),haut=(0,.95,.3)).items():
                yield n+'_'+nm,np.array(p,float),np.array(p,float)+np.array(d)*10,85,1100,800,(0,1,0)
ouv='ouvert' in grp
pose=dict(O1) if ouv else dict(F0)
pr=scene(pose,0,ouv)
noms=[p['noeud'] for p in pr];mats=[p['mat'] for p in pr];mod=[p['modele'] for p in pr]
of=np.cumsum([0]+[len(p['I']) for p in pr])
import time
im_=[]
for nom,o,c,fv,w,h,haut in vues(grp):
    t0=time.time()
    C=cam(np.array(o)*IN,np.array(c)*IN,fv,w,h,haut)
    a=rendre(pr,C,tt=256,near=.03);b=rendre(pr,C,tt=256,cull=False,near=.03)
    za,zb=a[2],b[2]
    m=np.isfinite(zb)&(~np.isfinite(za)|(za>zb+.0015))
    e,n=nd.label(m,np.ones((3,3)))
    L=[]
    if n:
        s=nd.sum(m,e,range(1,n+1));
        for k in np.argsort(-s)[:14]:
            if s[k]<12: break
            yx=np.argwhere(e==k+1);
            tb=b[1][yx[:,0],yx[:,1]];pi=np.searchsorted(of,tb,side='right')-1
            v,ct=np.unique(pi,return_counts=True);q=v[np.argmax(ct)]
            sel=yx[pi==q];y,x=sel[len(sel)//2];z=zb[y,x];p=C['o']+z*(C['f']+C['r']*(x+.5-w/2)/C['foc']-C['u']*(y+.5-h/2)/C['foc'])
            ecart=np.median(np.where(np.isfinite(za[sel[:,0],sel[:,1]]),za[sel[:,0],sel[:,1]],99)-zb[sel[:,0],sel[:,1]])/IN
            cm2=s[k]*(z/C['foc'])**2*1e4
            L.append('   %5d px %7.1f cm2 trou de %6.2f po  %s/%s [%s] vers (%.1f, %.1f, %.1f) px(%d,%d)'%(s[k],cm2,ecart,mod[q],noms[q],mats[q],*(p/IN),x,y))
    print('%s : %d px de dos sur %d (%.1f s)'%(nom,m.sum(),np.isfinite(zb).sum(),time.time()-t0));print('\n'.join(L),flush=True)
    img=a[0].copy();img[m]=(1,0,1);sauver(img,'dos_%s_%s.png'%(grp,nom))

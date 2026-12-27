# profil de couleurs le long d'une ligne de la capture de reference (coordonnees rendues a l'echelle 1280 x 800)
import sys, numpy as np
from PIL import Image
im=np.asarray(Image.open('H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/images/16c_mfd_capture_moteur_coupe.jpg').convert('RGB')).astype(int)
def nom(c):
    r,g,b=c; M=max(c); m=min(c)
    if M<45: return 'noir'
    if M-m<40: return 'gris%d'%(round((r+g+b)/3/16)*16)
    if r>150 and g>150 and b<120: return 'jaune'
    if r>g+50 and r>b+50: return 'rouge'
    if g>r+50 and g>b+50: return 'vert'
    if g>100 and b>100 and r<min(g,b)-40: return 'cyan'
    return 'c%d,%d,%d'%(r//32*32,g//32*32,b//32*32)
def ligne(axe,p,a=0,b=None,ep=1):
    """axe 'h' : ligne horizontale y=p (pixels 1920), de a a b"""
    L=im[p,a:b] if axe=='h' else im[a:b,p]
    if ep>1: L=(im[p-ep//2:p+ep//2+1,a:b].mean(axis=0) if axe=='h' else im[a:b,p-ep//2:p+ep//2+1].mean(axis=1)).astype(int)
    r=[]; d=0; n0=nom(L[0])
    for i in range(1,len(L)+1):
        n=nom(L[i]) if i<len(L) else None
        if n!=n0:
            moy=L[d:i].mean(axis=0).astype(int)
            r.append((n0,round((a+d)/1.5,1),round((a+i)/1.5,1),tuple(int(v) for v in moy))); d=i; n0=n
    return r
if __name__=='__main__':
    for s in sys.argv[1:]:
        axe,p,*ab=s.split(':'); p=int(float(p)); a,b=(int(x) for x in ab[0].split('-')) if ab else (0,None)
        print('##',s,'(y' if axe=='h' else '(x','= %.1f)'%(p/1.5))
        print('  '.join('%s %.1f-%.1f %s'%(n,u,v,'' if n=='noir' else ','.join(map(str,m))) for n,u,v,m in ligne(axe,p,a,b)))

# photo Daher b : lit des points du cote fuselage de la roue avec la camera deja calee par la recherche (focale 3500). d = profondeur derriere le plan de la levre (vers l'exterieur)
import sys, numpy as np
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils'); sys.dont_write_bytecode=True
import mesure_b as mb
np.set_printoptions(suppress=True,precision=2,linewidth=190)
C=mb.cam(3500); L=-2.77
px=lambda x,y:(747+x*116.0/685,643+y*237.0/1400)
def au(x,y,d): p=mb.pt(C,px(x,y),x=L+d); return p[1],p[2]            # (a vers l'avant, h)
def axe(x,y):
    D=np.linspace(-1.5,3,451); e=[np.hypot(*(mb.proj(C,(L+d,0,0))-np.array(px(x,y)))) for d in D]; i=int(np.argmin(e)); return D[i],e[i]
def cercle(x,y,R):
    D=np.linspace(-1.5,4,1101); r=np.array([np.hypot(*au(x,y,d)) for d in D]); s=np.sign(r-R); k=np.nonzero(s[1:]!=s[:-1])[0]; return [(D[i],*au(x,y,D[i])) for i in k]
def ell(pts,R=None):
    """cercle sur l'axe : pour des points d'un meme cercle centre, profondeur ou tous ont le meme rayon"""
    best=None
    for d in np.linspace(-1.5,4,1101):
        r=np.array([np.hypot(*au(x,y,d)) for x,y in pts]); s=r.std()
        if best is None or s<best[0]: best=(s,d,r.mean(),r)
    return best
if __name__=='__main__':
    print('axe du bouchon',axe(297,703))
    print('bouchon',ell([(250,690),(345,715),(290,607),(305,800)]))
    print('levre',ell([(35,560),(650,850),(275,40),(405,1365)]))
    print('arete claire de l ecrou (bord ext)',ell([(300,556),(392,690),(345,852),(262,640)]))
    print('anneau a oreilles bord ext droit',ell([(482,760),(470,650),(330,515),(400,893)]))
    for nom,q in (('oreille haute, trou',(403,480)),('oreille basse, trou',(470,868)),('oreille haute, pointe',(395,452)),('oreille basse, pointe',(480,885))):
        for d in (.6,.83,1.0): a,h=au(*q,d); print(nom,'d',d,'a %.2f h %.2f R %.2f ang %.0f'%(a,h,np.hypot(a,h),np.degrees(np.arctan2(h,a))))
    for nom,q in (('ecrou haut, bout',(378,292)),('ecrou haut, milieu',(440,290)),('ecrou bas, bout',(350,952)),('ecrou bas, milieu',(425,945)),('ecrou droite, bout',(545,1085)),('valve, capuchon bout',(388,1075)),('valve, capuchon base',(478,1070)),('valve, ecrou rond',(525,1060))):
        print(nom,[tuple(np.round(v,2)) for v in cercle(*q,3.0)],'| d=.4',np.round(au(*q,.4),2),'d=.8',np.round(au(*q,.8),2),'d=1.2',np.round(au(*q,1.2),2),'d=1.7',np.round(au(*q,1.7),2))
    for nom,P in (('etiquette',[(228,352),(303,345),(195,672),(245,672)]),('repere rouge',[(310,45),(405,70),(322,75),(380,103)]),('fenetre haute',[(445,440),(430,420),(515,350),(560,440)]),('fenetre basse',[(485,905),(500,960),(548,980),(550,935)])):
        for q in P: print(nom,q,'d=0',np.round(au(*q,0),2),'d=.5',np.round(au(*q,.5),2),'d=1',np.round(au(*q,1.0),2),'d=1.77',np.round(au(*q,1.77),2))

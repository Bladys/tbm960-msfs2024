from tri import *
DEG=86.0
f934=zz(120,40,7.6); f846=zz(40,60,1900/340); f874=zz(230,0,9.5); f906=zz(340,0,1900/180)
Lm=float(PC.abscisse(33.0,y=PC.yd(33.0)+PC.JEU)); C=PC.pt(float(PC.sl(Lm,1))+PC.JEU,Lm,1,0.0)
tip={'874':f874((80,950))[0],'906':f906((70,990))[0],'934':f934((80,1330))[0]}
SS=np.linspace(31.5,69.5,77); LL=np.linspace(24,43,77)
_c={}
def carte(im,d):
    if (im,d) not in _c:
        X=np.array([PC.pt(s,l,1,d) for s in SS for l in LL]); q=proj(im,PC.tourne_porte(X,1,DEG).reshape(-1,3)); dq=np.array(tip[im])-proj(im,PC.tourne_porte(np.atleast_2d(C),1,DEG).reshape(-1,3))[0,:2]
        from scipy.interpolate import LinearNDInterpolator
        V=np.array([(s,l,x[1]-PC.yd(s)) for (s,l),x in zip([(s,l) for s in SS for l in LL],X)]); _c[(im,d)]=(LinearNDInterpolator(q[:,:2]+dq,V),dq)
    return _c[(im,d)]
def m(im,f,D,prof=(.14,.6,1.0)):
    for k,P in D.items():
        print(im,'%-20s'%k,' | '.join('d%.1f '%d+' '.join('(s %.2f, l %.2f, y+%.2f)'%tuple(a) for a in carte(im,d)[0](np.array(f(*P)))) for d in prof))
m('934',f934,{'bord bas':[(80,1330),(580,910),(1180,470)],'loquet av vis':[(290,1285)],'verrou av brun':[(480,1225),(330,1350)],'tringle claire':[(570,1140),(650,1070)],'piece rouge':[(730,1015),(975,850)],'plot blanc':[(665,975)],'bloc brun':[(1310,650),(1455,560)],'clip U':[(1515,530)],'boulons levier':[(1605,205),(1685,178)],'levier pied-bout':[(1620,230),(1700,300),(1670,400)],'fond canal':[(1000,820),(1400,540)]})
m('874',f874,{'coin':[(80,950)],'verrou':[(700,680),(590,980),(790,700)],'platine':[(900,320),(1060,340),(700,640),(840,680)],'rainure':[(1160,210),(840,690)],'plots':[(890,160),(460,820),(550,440)],'nerv pied av':[(1100,610)],'nerv1 bas':[(1250,540),(1000,870)]})
m('906',f906,{'coin':[(70,990)],'verrou':[(850,620),(650,1020),(970,690)],'platine':[(1140,220),(1290,260),(850,600),(940,620)],'plots':[(1130,30),(520,820),(700,375)]})

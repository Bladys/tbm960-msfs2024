# -*- coding: utf-8 -*-
"""Arriere de la porte du TBM 900 (z1ljcq) mesure avec la camera de m_porte900g (section tiree vers le 960)."""
from m_porte900e import *
R=json.load(open("cam900g.json")); cams=[np.array(R["1"][0]),np.array(R["0"][0])]
def inv(cam,p,v,plie,tf,x0=(-83,4.5)):
    f=lambda z: proj(cam[:N],np.array([[z[0],z[1],v-(tf*max(0,PLI-z[0]) if plie else 0)]]))[0]-np.array(p,float); s=least_squares(f,x0,x_scale=[2,1]); return s.x if np.abs(s.fun).max()<.5 else np.array([np.nan]*2)
AR=[(850,485.5),(893,486.5),(950,479),(1000,468),(1050,457),(1100,447),(1200,430),(1255,420)]; PI=[(850,505),(893,497.5),(950,491),(1000,480),(1050,469),(1100,461),(1200,443),(1255,433)]; BO=[(850,525.3),(915,516),(1000,501),(1095,488),(1170,474),(1255,461)]
HS=[(930,293),(1000,262),(1060,235),(1100,215),(1190,170)]; HI_=[(930,312),(1000,285),(1060,262),(1150,220),(1235,200)]; FENTE=[(1152,180),(1187,170)]; BOUT=[(1165,133),(1205,160),(1230,185),(1245,195),(1262,212)]; RAMPE=[(1225,225),(1245,255),(1262,285)]
for i,x in enumerate(cams):
    y=dict(zip(NOMS,x[N:])); tf=y["tf"]; print("camera",i,"tf %.3f"%tf)
    print(" arete basse, epaisseur .71 :"," ".join("(%d) a%.1f x%.2f"%(p[0],z[0],uf(z[0])-z[1]+.03) for p in AR for z in [inv(x,p,.71,1,tf)])); print(" arete basse, epaisseur .40 :"," ".join("(%d) a%.1f x%.2f"%(p[0],z[0],uf(z[0])-z[1]+.03) for p in AR for z in [inv(x,p,.40,1,tf)]))
    print(" pied, v .14 :"," ".join("(%d) a%.1f x%.2f"%(p[0],z[0],uf(z[0])-z[1]+.03) for p in PI for z in [inv(x,p,.14,1,tf)])); print(" bord libre v .12 :"," ".join("(%d) a%.1f x%.2f"%(p[0],z[0],uf(z[0])-z[1]+.03) for p in BO for z in [inv(x,p,.12,1,tf)]))
    print(" haut du voile, bande droite v .14 :"," ".join("(%d) a%.1f u%.2f"%(p[0],z[0],z[1]) for p in HS for z in [inv(x,p,.14,0,tf,(-83,1.2))])); print(" bas du voile, plateau plie v .71 :"," ".join("(%d) a%.1f u%.2f"%(p[0],z[0],z[1]) for p in HI_ for z in [inv(x,p,.71,1,tf,(-83,2))]))
    print(" fente fine :"," ".join("(%d) a%.1f u%.2f"%(p[0],z[0],z[1]) for p in FENTE for z in [inv(x,p,.14,0,tf,(-86,1.))])); print(" bout arriere (v .14 droit | plie) :"," ".join("(%d,%d) a%.1f u%.2f | a%.1f u%.2f"%(*p,*z,*w) for p in BOUT for z,w in [(inv(x,p,.14,0,tf,(-87,1.)),inv(x,p,.14,1,tf,(-87,2.)))]))
    print(" rampe arriere, plateau v .71 plie :"," ".join("(%d) a%.1f u%.2f"%(p[0],z[0],z[1]) for p in RAMPE for z in [inv(x,p,.71,1,tf,(-86,3.))]))
    print(" devant : arete",[ "a%.1f x%.2f"%(z[0],uf(z[0])-z[1]+.03) for p in ARETE for z in [inv(x,p,.71,1,tf,(-72,4.5))]]," pied",[ "a%.1f x%.2f"%(z[0],uf(z[0])-z[1]+.03) for p in PIED for z in [inv(x,p,.14,1,tf,(-72,5.))]]," haut",["a%.1f u%.2f"%(z[0],z[1]) for p in HAUT for z in [inv(x,p,.71,1,tf,(-72,2.))]])
    print(" pli",["a%.1f u%.2f"%(z[0],z[1]) for p in PLIS for z in [inv(x,p,.71,0,tf,(-80,3.))]])

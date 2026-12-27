# -*- coding: utf-8 -*-
from m_porte900h import *
x=np.array(json.load(open("cam900h.json"))[0]); y=dict(zip(NOMS2,x[N:]))
AR=[(850,485.5),(893,486.5),(950,479),(1000,468),(1050,457),(1100,447),(1200,430),(1255,420)]; PI=[(850,505),(893,497.5),(950,491),(1000,480),(1050,469),(1100,461),(1200,443),(1255,433)]; BO=[(850,525.3),(915,516),(1000,501),(1095,488),(1170,474),(1255,461)]
HS=[(930,293),(1000,262),(1060,235),(1100,215),(1190,170)]; HI_=[(930,312),(1000,285),(1060,262),(1150,220),(1235,200)]; FENTE=[(1152,180),(1187,170)]; BOUT=[(1165,133),(1190,170),(1205,160),(1230,185),(1245,195),(1262,212)]; RAMPE=[(1225,225),(1245,255),(1262,285)]
PAT=[(1046,440),(1052,435),(1085,430.5),(1106,431.5),(1118,436),(1121,439),(1104,447),(1075,452),(1050,456)]
f=lambda P,v,pl,x0=(-80,3.),k="x": " ".join(("(%d) a%.1f x%.2f"%(p[0],z[0],uf(z[0])-z[1]+.03)) if k=="x" else "(%d) a%.1f u%.2f"%(p[0],z[0],z[1]) for p in P for z in [inv2(x,p,v,pl,x0)])
print("vis arriere",np.round(y["r0"]+y["pr"]*np.arange(6),2)); print("vis milieu",np.round(y["m0"]+y["pm"]*np.arange(6),2)); print("vis avant",np.round(y["av0"]+y["pav"]*np.arange(8),2))
for v in (.55,.69): print("arete basse v %.2f :"%v,f(ARETE,v,1,(-72,4.5))); print("   derriere :",f(AR,v,1,(-83,4.5)))
print("pied v .14 :",f(PIED,.14,1,(-72,5.5))); print("   derriere :",f(PI,.14,1,(-83,5.5))); print("bord v .12 :",f(BO,.12,1,(-83,6)))
print("arete haute v .69 :",f(HAUT,.69,0,(-75,2),"u")); print("cassure v .69 :",f(PLIS,.69,0,(-78,3),"u"))
print("haut du voile (bande droite) v .14 :",f(HS,.14,0,(-83,1.2),"u")); print("bas du voile (plateau) v .69 :",f(HI_,.69,1,(-83,2.),"u"))
print("trait fin v .14 :",f(FENTE,.14,0,(-86,1.),"u")); print("bout, v .14 droit :",f(BOUT,.14,0,(-87,1.),"u")); print("bout, v .14 plie :",f(BOUT,.14,1,(-87,2.),"u")); print("rampe arriere v .69 plie :",f(RAMPE,.69,1,(-86,3.),"u")); print("rampe arriere v .14 plie :",f(RAMPE,.14,1,(-86,3.),"u"))
print("tampon v .72 plie :",f(PAT,.72,1,(-84,5),"u"))

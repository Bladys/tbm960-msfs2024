exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v3/essai.py").read())
base=dict(XC=390.,BAS=(-82.,-40.),HAUT_=(42.,120.),LARG=19.,LONG=92.,B0=6.5,INCL=math.radians(22),PHI2=math.radians(86),L1=8.,L3=22.,L5=12.,T_BORD=-8.7,Z_BORD=18.)
for k in (dict(),dict(L3=26.,L5=16.),dict(T_BORD=-9.2,Z_BORD=17.5,L3=20.,L5=16.)):
    print("==",k)
    try: regle(**{**base,**k}); tableau(eyes={a:CAM[a] for a in ("pilote","ouverte","ouverte_bas","cabine")})
    except Exception as x: print("ECHEC",repr(x)[:300])

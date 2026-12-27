exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v3/essai.py").read())
base=dict(XC=390.,BAS=(-82.,-40.),HAUT_=(42.,120.),LARG=18.,LONG=92.,B0=6.,INCL=math.radians(24),FACETTE=math.radians(118),L1=8.,L3=21.,L5=14.,T_BORD=-8.7,Z_BORD=19.)
for k in (dict(),dict(Z_BORD=20.),dict(Z_BORD=20.,T_BORD=-9.2,L3=24.),dict(FACETTE=math.radians(115),Z_BORD=20.)):
    print("==",k)
    try: regle(**{**base,**k}); tableau(eyes={a:CAM[a] for a in ("pilote","ouverte","ouverte_bas","cabine")})
    except Exception as x: print("ECHEC",repr(x)[:300])

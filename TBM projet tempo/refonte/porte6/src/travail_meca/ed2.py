f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,1)
r('"PP_PENE_AV": (184.0, 16.0)','"PP_PENE_AV": (184.0, 15.0)')
r('GACHE = (33.0, 21.0)','GACHE = (32.0, 9.0, 34.0)')
r('# demi-longueur et demi-largeur de la decoupe des gaches','# demi-longueur de la decoupe des gaches, son bord cabine et sa largeur')
r('w = float(CL.w(l)); lo, hi = u - GACHE[1], u + GACHE[1]; A.append((l, GACHE[0], max(lo, 4.0)))','w = float(CL.w(l)); lo = GACHE[1]; hi = min(lo + GACHE[2], w + float(BN.w(l)) - 3.6); A.append((l, GACHE[0], lo))')
r('g = q(_poly(58, 37, 8, pas=18), zp - 3, zp, .9)','yc = GACHE[1] + GACHE[2] / 2 - _u_tot(k)[1] - .6; g = q(_poly(57, 30, 7.5, 0, yc, pas=18), zp - 3, zp, .9)')
r('((-20.5, -10.5), (20.5, -10.5), (-20.5, 10.5), (20.5, 10.5))','((-20.5, yc - 7.8), (20.5, yc - 7.8), (-20.5, yc + 7.8), (20.5, yc + 7.8))')
r('a, b = GACHE; lo = max(u - b, 4.0); c = []; q = [(l - a, lo), (l + a, lo), (l + a, u + b), (l - a, u + b)]','a, lo = GACHE[:2]; hi = min(lo + GACHE[2], float(CL.w(l) + BN.w(l)) - 3.6); c = []; q = [(l - a, lo), (l + a, lo), (l + a, hi), (l - a, hi)]')
s=s.replace('A), r=3.0, prof=7.0','A), r=2.4, prof=7.0').replace('r=3.0, prof=7.0','r=2.4, prof=7.0')
open(f,"w",encoding="utf-8").write(s)

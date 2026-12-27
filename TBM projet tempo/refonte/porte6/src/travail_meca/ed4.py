f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,1)
r('l = _st(13.0); d = D0(l); a = np.r_[np.linspace(-150, 95, 12), 135, 172] * RAD','l = _st(16.0); d = D0(l); a = np.r_[np.linspace(-125, 85, 9), 150] * RAD')
r('S = ((3.8, .1), (.4, .1), (-1.35, 1.0), (-1.2, 1.9), (.7, 3.6), (-1.35, 5.2), (-1.2, 6.2), (.7, 7.9), (-1.35, 9.6), (-1.0, 10.8), (.9, 12.6), (3.8, 14.2))','S = ((3.8, .1), (.4, .1), (-1.35, 1.4), (.7, 3.9), (-1.35, 5.8), (.7, 8.2), (-1.35, 10.2), (3.8, 14.2))')
r('l = _st(14.0); d = D0(l); k = 1 - .35','l = _st(18.0); d = D0(l); k = 1 - .35')
r('v = revolution([(-.01, r * 1.5), (.018, r * 1.5), (.030, r * 1.05), (.052, r * .75), (.058, 0)], 7, "acier_phosphate", seuil=60)','v = revolution([(-.006, r * 1.45), (.046, r * .95), (.054, 0)], 7, "acier_phosphate", seuil=60)')
open(f,"w",encoding="utf-8").write(s)

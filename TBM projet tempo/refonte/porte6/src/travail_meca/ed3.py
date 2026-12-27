f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,1)
r('PART = .52                                                                            # part du clair dans la largeur du cadre','def PART(l): l = np.asarray(l, float) % TOUR; return (.52 + .36 * lisse_(l, 1645, 1695) * (1 - lisse_(l, 1780, 1828)))[:, None]          # part de l\'habillage dans la largeur du cadre ; plus large autour de la bague d\'air')
s=s.replace("(1 - PART)","(1 - PART(l))").replace("_cE(l) * PART +","_cE(l) * PART(l) +")
r('return l, min(max(u, AN_R + 5), float(CL.w(l)) - AN_R - 4) if CL.w(l) > 2 * AN_R + 10 else float(CL.w(l)) / 2, CL','return l, float(CL.w(l)) / 2, CL')
r('c = np.concatenate([_cA(li), _cM(li), _cN(li), _cE(li)])','li = np.array([li]); c = np.concatenate([_cA(li), _cM(li), _cN(li), _cE(li)])')
open(f,"w",encoding="utf-8").write(s)

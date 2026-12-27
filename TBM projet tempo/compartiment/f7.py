import sys
from f6 import *
import f6 as S6
for im, n in (("846", 5), ("934", 4), ("854", 5)): SOU[im] = SOU[im][n:]                    # on garde le bord avant de la porte de soute, pas son coin
STP3 = np.array([69.85, 32.2, -5.70, -6.73]); SST3 = np.array([.10, .25, .05, .03])
def suite(ims, f, w, n=100, lie=.02, sf=.12):
    P = [STP3.copy()]
    for im in ims:
        if im in SOU: s = seul(im, f, -6.73); P.append(np.r_[s.x[:6], np.log(f), s.x[6], 0, 0])
        else: P.append(np.r_[regarde(np.array([18 + 40 * f / 1450, 8.0, -40]), np.array([18, 3, -48.0]), f), 0, 0, 0])
    return ajuste(ims, np.r_[np.concatenate(P), XP.ravel()], w, n, f0=f, sf=sf, lie=lie, st=STP3, sst=SST3, sc=12, sk=.04)
if __name__ == "__main__":
    ims = sys.argv[1].split(","); out = sys.argv[2]; w = dict(soute=.7, ar=.7, bas=2.0, av=.7)
    for f in [float(x) for x in sys.argv[3].split(",")]:
        s = suite(ims, f, w); print("=== f", f, "cout %.1f" % s.cost); montre(s.x, ims); R = res(s.x, ims); G.bil(R); np.save(os.path.join(D, "%s_%d.npy" % (out, f)), s.x); G.NC = NC; G.dessine3(s.x, ims, "%s_%d_" % (out, f)); sys.stdout.flush()

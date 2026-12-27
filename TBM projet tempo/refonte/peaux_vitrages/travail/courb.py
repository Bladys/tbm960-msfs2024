import sys, os, numpy as np
SF = sys.argv[1]; sys.path[:0] = [SF, os.path.dirname(SF)]
import surface_fuselage as S, surface_lisse as SL
th = np.radians(np.arange(0, 180.01, 1.0)); 
for nom, A in (("AV", np.arange(-74, -170.5, -4.0)), ("MI", np.arange(-171, -274, -6.0)), ("AR", np.arange(-275, -363, -6.0))):
    TT, AA = np.meshgrid(th, A, indexing="ij"); P = SL.point(TT, AA); N = SL.normale(TT, AA); ds = np.linalg.norm(np.diff(P, axis=0), axis=2); dn = np.degrees(np.arccos(np.clip((N[1:] * N[:-1]).sum(2), -1, 1)))
    k = dn / ds                                          # degres par pouce, en travers
    print(nom, "courbure en travers (deg/po) : p95 sur a, tous les 6 deg"); print(" ".join("%3d:%4.1f" % (t, np.percentile(k[t:t + 6].max(0), 90)) for t in range(0, 180, 6)))
    print("   pas en pouces par degre", " ".join("%3d:%.3f" % (t, ds[t].max()) for t in range(0, 180, 12)))
    B = np.arange(A[0], A[-1] - .01, -1.0); TT, AA = np.meshgrid(th[::3], B, indexing="ij"); P = SL.point(TT, AA); N = SL.normale(TT, AA); dn = np.degrees(np.arccos(np.clip((N[:, 1:] * N[:, :-1]).sum(2), -1, 1))); g = dn[1:-1]
    print("   courbure en long (deg/po) : p97 sur theta"); print(" ".join("%d:%.1f" % (B[i], np.percentile(g[:, i:i + 3], 97)) for i in range(0, len(B) - 3, 3)))

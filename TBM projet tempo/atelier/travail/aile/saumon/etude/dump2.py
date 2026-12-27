import sys, json
a = sys.argv[sys.argv.index("--") + 1:]; sys.path[:0] = [a[0], a[1]]
import pieces_aile_saumon as M, numpy as np, tolerie as T
C = T.direct(M.uvq(M.COUV)); D = T.decale(C, -.018); E = T.serre(T.propre(D), .8, 1.2)
np.set_printoptions(precision=3, suppress=True, linewidth=200)
print("COUV", M.COUV[:, :].tolist().__len__()); 
for n, X in (("couv", C), ("decale", D), ("serre", E)):
    q = -X[:, 0]; k = ((q > 239.3) & (X[:, 1] < -6.5)) | ((q > 243.0) & (X[:, 1] > .5)); print("DUMP", n, np.round(np.c_[q, X[:, 1]][k], 2).tolist())
W = M.contour_winglet(); k = ((W[:, 0] > 239.0) & (W[:, 0] < 246.5) & (W[:, 1] < -6.0) & (W[:, 1] > -9)) | ((W[:, 0] > 243.0) & (W[:, 0] < 246.5) & (W[:, 1] > .5) & (W[:, 1] < 6)); print("DUMP winglet", np.round(W[k], 2).tolist())

from camera import *
A, B, w = F.AXES["PORTE_SOUTE"]; A, B = np.array(A), np.array(B); u = (B - A) / np.linalg.norm(B - A)
a = np.linspace(-77.5, -92, 9); P = A + ((a - A[2]) / u[2])[:, None] * u; X = S.flanc(P[:, 1], a, 1); print("axe x  ", np.round(P[:, 0], 2)); print("peau x ", np.round(X[:, 0], 2)); print("retrait", np.round(X[:, 0] - P[:, 0], 2)); print("axe y  ", np.round(P[:, 1], 2))
k, C = F.contour("soute"); C = T.serre(C, .5, .5); Q = k.point(C); m = Q[:, 1] > 7.0
for q in Q[m][::4]: print("  contour haut", np.round(q, 2))
print("extremes", np.round(Q.min(0), 2), np.round(Q.max(0), 2))
# largeur du flanc au droit du coffre
for y in (8, 4, 0, -4, -8, -12, -14): print(y, np.round(S.flanc(np.full(4, float(y)), np.array([-76., -81, -86, -91]), 1)[:, 0], 2))
n = k.normale(k.flanc([(-84, 8.0), (-84, 0.0), (-84, -9.5), (-84, -13.5)])); print("normales y=8, 0, -9.5, -13.5", np.round(n, 3).tolist())

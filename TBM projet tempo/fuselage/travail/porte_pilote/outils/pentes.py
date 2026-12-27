import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from relief_test import *
import pieces_fus_porte_pilote as Q
fs = np.array(sorted(FACE_S)); D = lambda s: np.interp(s, fs[:, 0], fs[:, 2])
BC, BF, PC, PF = (np.array(t, float) for t in (BASE_C, BASE_F, PENTE_C, PENTE_F))
BC2 = [(0.0, -1.06), (36.0, -1.03), (41.0, -.80), (72.0, -.80), (76.0, -.84), (92.0, -.86), (94.5, -.86), (97.0, -1.24), (99.0, -1.37), (101.5, -1.38), (104.5, -1.08), (109.0, -1.08), (TOUR, -1.06)]
BF2 = [(0.0, -1.78), (1.5, -1.72), (3.5, -1.46), (5.0, -1.20), (8.0, -1.02), (12.0, -.84), (16.0, -.80), (45.0, -.80), (50.0, -.80), (100.0, -1.6), (106.0, -1.85), (115.0, -1.82), (TOUR, -1.78)]
DC = [(61.0, 0), (62.5, .10), (63.1, .15), (64.1, .16), (65.9, .26), (67.6, .36), (69.0, .39), (69.8, .39), (70.7, .42), (71.3, .43), (72.2, .36), (73.9, .15), (75.7, .05), (78.0, .03), (80.0, 0)]
f = lambda t, s: np.interp(s, *np.array(t, float).T)
sc = np.array(sorted(set(PC[:, 0]) | {41., 43., 50., 64.2, 72.4, 76., 80., 92., 94.5, 97., 99., 101.5}))
pc = f(PC, sc) + (f(BC2, sc) - f(BC, sc) - f(DC, sc)) / (-.77 - D(sc)); print("PENTE_C = [" + ", ".join("(%.1f, %.2f)" % (a, b) for a, b in zip(sc, pc)) + "]")
sf = np.array(sorted(set(PF[:, 0]) | {1.5, 5., 8., 12., 16., 41., 50.})); pf = f(PF, sf) + (f(BF2, sf) - f(BF, sf)) / (-.77 - D(sf)); print("PENTE_F = [" + ", ".join("(%.1f, %.2f)" % (a, b) for a, b in zip(sf, pf)) + "]")

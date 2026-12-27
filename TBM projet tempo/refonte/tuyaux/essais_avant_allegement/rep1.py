from atelier import *
import numpy as np
M = np.load(MOI + "essais/m1.npy")
import neuf1 as N, pieces_alentour as PA
Q1 = PA._q1(); I = np.linalg.inv(Q1)
print("angle x", np.degrees(np.arccos(M[:3, 0] @ Q1[:3, 0])), "z", np.degrees(np.arccos(M[:3, 2] @ Q1[:3, 2])))
for n, p in {"A": (-2.19, -1.39, 1.67), "B": (.86, -1.39, 1.67), "C": (.86, 3.78, 1.67), "D": (-2.19, 3.78, 1.67), "anneau": (-.64, .30, 1.67), "cap": (-.64, .30, 4.79), "v1": (-.55, -1.05, 1.82), "v2": (.49, 1.01, 1.82), "v3": (-1.81, .91, 1.82), "conn": (-.67, 2.67, 1.67)}.items(): print(n, np.round((I @ (M @ [*p, 1]))[:3], 2))

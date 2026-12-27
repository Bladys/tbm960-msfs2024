# -*- coding: utf-8 -*-
"""Panneau superieur : positions finales avec la surface calee sur la plaquette ELT officielle"""
import plafond, plafond3, numpy as np
from scipy.optimize import least_squares
k = least_squares(lambda v: plafond3.res2(v, 1, 1), plafond.V); J = k.jac; sd = np.sqrt(np.diag(np.linalg.pinv(J.T @ J))); plafond.V = k.x
print("V final", k.x[:8].round(5), "pente %.1f +/- %.1f" % (np.degrees(k.x[4]), np.degrees(sd[4])), "sd", sd[:8].round(3))
import plafond2

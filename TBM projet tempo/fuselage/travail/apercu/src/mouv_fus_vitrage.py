# -*- coding: utf-8 -*-
"""Mouvements du module `vitrage` : issue de secours (cote droit) et ses poignees. numpy seul. Identite quand tout est ferme."""
import numpy as np
import cotes_fuselage as F

GROUPES = {"ISSUE": dict(anim="issue", parent="FUSELAGE", origine=(-25.2, 6.9, -182.4))}


def pose(M, e):
    return {"ISSUE": np.eye(4)}

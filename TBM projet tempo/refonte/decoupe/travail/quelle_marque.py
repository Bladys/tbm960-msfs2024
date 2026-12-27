"""quelle piece porte la marque sombre du panneau blanc : triangles proches du rayon, par niveau, matiere et noeud"""
import sys, os
T = "H:/TBM 980/TBM 960/TBM projet tempo"; sys.path.insert(0, T + "/refonte/decoupe"); sys.path.insert(0, T + "/refonte/avion/src")
from rapide import SC, VU
import numpy as np
import decoupe as DC
F = 1834.0; L, H = 400, 470; c = np.array((.62, -.35, -5.5)); d, az = 8.0, np.radians(118); y = (.35 - c[1]) / d; o = c + d * np.array([np.sin(az) * np.sqrt(1 - y * y), y, np.cos(az) * np.sqrt(1 - y * y)]); K = VU.camera(o[None], c[None], H / 2 / F)[0]; O, A, D = K[:3], K[3:6], K[6:9]; H_ = np.cross(D, A)
def proj(X): v = X - O; z = v @ A; return np.stack([L / 2 + F * (v @ D) / z, H / 2 - F * (v @ H_) / z], -1), z
for titre, dos, noms, q in (("ancien, niveau 0", T + "/refonte/avion/reference_model", ["FUSELAGE"], 0), ("neuf, niveau 0", T + "/refonte/avion/projet/model", [m[7:] for m in DC.MODELES], 0), ("neuf, niveau 1", T + "/refonte/avion/projet/model", [m[7:] for m in DC.MODELES], 1), ("neuf, niveau 2", T + "/refonte/avion/projet/model", [m[7:] for m in DC.MODELES], 2)):
    S = SC.charge(noms, {}, niveau=q, dossier=dos); print("==", titre)
    if q == 0 and noms == ["FUSELAGE"]: print({k: (getattr(v, "shape", None) or type(v).__name__) for k, v in S[0].items()})
    for s in S:
        X = next(np.asarray(v) for v in s.values() if getattr(v, "ndim", 0) == 3 and v.shape[1:] == (3, 3)); p, z = proj(X); m = p.mean(1); ok = (np.abs(m - (394, 146)) < 14).all(1) & (z.mean(1) < 9.0)
        if ok.any(): m = X[ok].mean(1); print("   %-26s %-26s %4d triangles, profondeur %.3f a %.3f, centre %s" % (s["noeud"], s.get("matiere", s.get("mat", "?")), ok.sum(), z[ok].min(), z[ok].max(), np.round(m.mean(0), 3)))

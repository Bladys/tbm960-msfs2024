import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
import numpy as np; TR = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"
import pickle
A = pickle.load(open(TR + "bouts2.pkl", "rb")); B = pickle.load(open(TR + "bouts.pkl", "rb")); print(type(A), len(A), {k: (v if not hasattr(v, "shape") else v.shape) for k, v in A[0].items()}); print(type(B), len(B), {k: (v if not hasattr(v, "shape") else v.shape) for k, v in B[0].items()})
try: C = pickle.load(open(TR + "rattache.pkl", "rb")); print(type(C), len(C)); print(str(list(C.items())[:2] if isinstance(C, dict) else C[:2])[:800])
except Exception as e: print("rattache", e)
try: C = pickle.load(open(TR + "bouts_libres.pkl", "rb")); print(type(C), len(C)); print(str(list(C.items())[:2] if isinstance(C, dict) else C[:2])[:800])
except Exception as e: print("libres", e)
b = {(x["no"], 0 if x["bout"] == 0 else 1): x for x in B}; a = {(x["no"], x["bout"]): x for x in A}
for n in (131, 79, 92, 97, 107, 109, 134, 138, 145, 148, 156, 161, 162, 169, 179, 196, 210, 220, 221, 104, 36, 82, 87, 88, 139):
    for i in (0, 1): print(n, i, {k: (round(float(v), 2) if isinstance(v, (float, np.floating)) else v) for k, v in a.get((n, i), {}).items() if k not in ("no", "bout", "P", "d")}, "||", {k: (round(float(v), 2) if isinstance(v, (float, np.floating)) else v) for k, v in b.get((n, i), {}).items() if k not in ("no", "bout", "P", "d", "piece")})

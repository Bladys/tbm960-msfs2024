import numpy as np, glob
for f in sorted(glob.glob("travail/vus_*.npz")):
    z = np.load(f, allow_pickle=True); print(f, {k: (z[k].shape if hasattr(z[k], "shape") else z[k]) for k in z.files}, [int(z[k]) for k in z.files if z[k].shape == ()])

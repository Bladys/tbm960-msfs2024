import sys,glob,numpy as np; sys.path[:0]=['outils','../socle']; import gltf_ecrit, morceaux as MO, lieux
f=glob.glob(lieux.D+'/zones/coque/**/ext_mesh.npz',recursive=True); print(f)
z=np.load(f[0],allow_pickle=True); print({k:z[k].shape for k in z.files})

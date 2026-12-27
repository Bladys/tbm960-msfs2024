import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("construire_train.py", [
('garde=np.concatenate([d[3] for d in DET]))\n    return R\n',
 'garde=np.concatenate([d[3] for d in DET]))\n    np.savez_compressed(os.path.join(SORTIE, "cachees_tout.npz"), noms=[o.name for o in P], os=[o["os"] for o in P], atlas=[o["atlas"] for o in P], n=[len(t) for t in T], tri=np.concatenate(T).astype(np.float32), garde=np.concatenate([g[q] for (o, g), q in zip(R, Q)]))          # pour train_avant/outils/trous_caches.py, sans Blender\n    return R\n'),
])

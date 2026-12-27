from q2 import *
obs = {'892': (126, -29), '880': (55, 41), '906': (26.6, -8.4), '865': (43.6, 1.6)}; poids = {'892': 1/133, '880': 1/105, '906': 1/24.5, '865': 1/46}
def J(n):
    b = pr(n, C0[None])[0, :2]; return np.stack([(pr(n, (C0 + e * .5)[None])[0, :2] - b) / .5 for e in np.eye(3)], 1)
for sel in (('892', '880', '906', '865'), ('892', '880'), ('906', '865', '892')):
    A = np.vstack([J(n) * poids[n] for n in sel]); b = np.concatenate([np.array(obs[n]) * poids[n] for n in sel]); x, r, *_ = np.linalg.lstsq(A, b, rcond=None); print(sel, 'direction', (x / np.linalg.norm(x)).round(2), 'norme', np.linalg.norm(x).round(2), 'en Q', (Q[:3, :3].T @ (x / np.linalg.norm(x))).round(2))

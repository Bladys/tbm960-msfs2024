# pieces_aile_jambe.py : normales fondues entre triangles voisins dans les conges (plus de facettes), maillages gardes d'un essai a l'autre dans un dossier choisi (CACHE_FONTE)
R = [
('''_CACHE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "travail", "aile", "integration", "train"))''',
 '''_CACHE = os.environ.get("CACHE_FONTE") or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "travail", "aile", "integration", "train"))'''),
('''def _normales(ob, f, M):
''',
 '''def _fondues(N, G_, V, F, ecart=.88):
    """fond les normales des coins d'un meme sommet quand elles different de moins de 28 degres, au prorata des aires : les conges de deux ou trois triangles ne montrent plus de facettes, une grande face plane reste plane, une arete vive reste vive"""
    S = F.ravel(); w = np.repeat(np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1), 3); o = np.argsort(S, kind="stable"); d = np.r_[0, np.nonzero(np.diff(S[o]))[0] + 1, len(o)]; I, J = [], []
    for a, b in zip(d[:-1], d[1:]): q = o[a:b]; I.append(np.repeat(q, b - a)); J.append(np.tile(q, b - a))
    I, J = np.concatenate(I), np.concatenate(J); ok = ((N[I] * N[J]).sum(1) > ecart) & ((G_[I] * G_[J]).sum(1) > .60); R_ = np.zeros_like(N); np.add.at(R_, I[ok], N[J[ok]] * w[J[ok], None]); R_ /= np.maximum(np.linalg.norm(R_, axis=1, keepdims=True), 1e-12); k = (R_ * G_).sum(1) < .55; R_[k] = N[k]; return R_


def _normales(ob, f, M):
'''),
('''k = (N * G_).sum(1) < .5; N[k] = G_[k]; me.normals_split_custom_set(''',
 '''k = (N * G_).sum(1) < .5; N[k] = G_[k]; N = _fondues(_fondues(N, G_, V, F), G_, V, F); me.normals_split_custom_set('''),
]

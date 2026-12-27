# -*- coding: utf-8 -*-


def _uv_vrais(P, S_, milieu):
    """depliage d'un solide entre sections de tailles differentes : la longueur mesuree sur chaque section, comptee depuis le point `milieu` ; sans cela le grain s'etire du bout etroit vers le milieu."""
    S_ = np.asarray(S_, float); n, m = S_.shape[:2]; H = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(np.concatenate([S_, S_[:, :1]], 1), axis=1), axis=2), axis=1)], 1); H = H - H[:, milieu:milieu + 1]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S_[:, milieu], axis=0), axis=1))]
    for k, f in enumerate(P.f):
        i = [divmod(int(v), m) for v in f]
        if len({a for a, _ in i}) != 2: continue
        q = {b for _, b in i}; P.uv[k] = [(s[a], H[a, m if (b == 0 and m - 1 in q) else b]) for a, b in i]
    return P


def coussin_accoudoir():
    """coussin clair de la poche d'accoudoir : assise derriere le bourrelet, puis dossier en demi-lune contre le fond de la poche, sous le bouton de deverrouillage [E] demande du joueur (richesse de 930_8), poche et bourrelet [M]."""
    S_ = np.array([_coupe_coussin(float(v)) for v in _ACO]); return lisse(_uv_vrais(loft(S_, "cuir_clair"), S_, 5), 60)

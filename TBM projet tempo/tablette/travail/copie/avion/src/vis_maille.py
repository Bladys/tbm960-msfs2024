# -*- coding: utf-8 -*-
"""Maillages du visionneur : sommets de 16 octets (positions et images sur 16 bits, normales octaedriques), ranges par ecarts pour bien se compresser. Commun a visionneur_donnees.py et a visionneur_famille.py."""
import numpy as np


def octaedre(n):
    n = n / np.maximum(np.abs(n).sum(1), 1e-12)[:, None]; s = np.where(n >= 0, 1.0, -1.0)
    return np.where(n[:, 2:3] >= 0, n[:, :2], (1 - np.abs(n[:, [1, 0]])) * s[:, :2])


def zigzag(d):
    """Ecarts de 16 bits signes, ranges pour que les petits nombres aient l'octet haut a zero."""
    d = d.astype(np.int32); d = (d + 32768) % 65536 - 32768; return ((d << 1) ^ (d >> 31)).astype(np.uint16)


def plans(a):
    """Octets bas puis octets hauts."""
    b = a.astype("<u2").view(np.uint8).reshape(-1, 2); return b[:, 0].tobytes() + b[:, 1].tobytes()


class Sac:
    """Suite de pieces : S et I (listes de tableaux codes piece par piece, donc deplacables en bloc), pieces (dictionnaires pour la page)."""

    def __init__(self): self.pieces, self.S, self.I, self.ns, self.ni = [], [], [], 0, 0

    def ajoute(self, o, M, base, uv_ech=1.0, uv_dec=0.0, poids=None):
        """Ajoute un maillage : sommets uniques dans l'ordre d'apparition. poids : fonction (positions apres M) -> valeur 0 a 1 par sommet (cable a deux bouts ou chaine souple) ; sinon 1."""
        me = o.data; nv, nl = len(me.vertices), len(me.loops); co = np.zeros(nv * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        vi = np.zeros(nl, np.int64); me.loops.foreach_get("vertex_index", vi); nr = np.zeros(nl * 3); me.corner_normals.foreach_get("vector", nr); R = M[:3, :3] / np.cbrt(abs(np.linalg.det(M[:3, :3]))); nr = nr.reshape(-1, 3) @ R.T
        uv = np.zeros(nl * 2); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); uv[:, 1] = 1 - uv[:, 1]; uv = (uv if uv_ech == 1 else uv - np.round((uv.min(0) + uv.max(0)) / 2)) * uv_ech + uv_dec; assert uv.min() > -.002 and uv.max() < 1.002, (o.name, uv.min(), uv.max())
        w = np.ones(nv) if poids is None else np.clip(np.asarray(poids(co), float), 0, 1)
        lo, hi = co.min(0), co.max(0); t = np.maximum(hi - lo, 1e-6)
        S = np.zeros((nl, 8), np.uint16); S[:, :3] = np.round((co[vi] - lo) / t * 65535); S[:, 3] = np.round(w[vi] * 65535)
        S[:, 4:6] = np.round(np.clip(octaedre(nr), -1, 1) * 32767).astype(np.int16).view(np.uint16); S[:, 6:8] = np.round(np.clip(uv, 0, 1) * 65535)
        me.calc_loop_triangles(); T = np.zeros(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("loops", T)
        _, prem, inv = np.unique(S[T].copy().view("V16")[:, 0], return_index=True, return_inverse=True); rang = np.empty(len(prem), np.int64); od = np.argsort(prem); rang[od] = np.arange(len(prem)); I = rang[inv.ravel()]; U = S[T][prem[od]]; assert len(U) < 65536, o.name
        haut = np.maximum.accumulate(np.r_[-1, I[:-1]]) + 1; self.I.append((haut - I).astype(np.uint16)); self.S.append(zigzag(np.diff(U.astype(np.int32), axis=0, prepend=np.zeros((1, 8), np.int32))))
        base.update(v=[self.ns, len(U)], i=[self.ni, len(I)], lo=[round(float(x), 5) for x in lo], t=[round(float(x), 5) for x in t], tri=len(I) // 3); self.pieces.append(base); self.ns += len(U); self.ni += len(I)

    def joint(self, pieces, S, I):
        """Ajoute les pieces d'un autre sac, deja codees ; rend leur premier rang."""
        n0 = len(self.pieces)
        for p in pieces:
            p = dict(p); p["v"] = [p["v"][0] + self.ns, p["v"][1]]; p["i"] = [p["i"][0] + self.ni, p["i"][1]]; self.pieces.append(p)
        self.S.append(S); self.I.append(I); self.ns += len(S); self.ni += len(I); return n0

# -*- coding: utf-8 -*-
"""Cherche, pour chaque commande gênante, une petite boîte (« prise ») qui se clique bien sans couvrir ses voisines. Résultat dans essai/prises_cherchees.json ; ecrit_prises.py en fait prises.json.

    python outils/cherche_prises.py [--export dossier] [--duree 80] [NOEUD:NOEUD_FIXE ...]

La boîte est parallèle aux axes du modèle au repos, depuis l'origine du nœud. Elle est jugée sur les mêmes regards que boites.py : part des points visibles de la commande qui répondent, part des points visibles des voisines qu'elle vole."""
import argparse, itertools, json, os, sys, time
import numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/") + "/"; sys.path[:0] = [ICI, ICI + "outils"]
import boites
RAYONS = 10
GENANTES = {"SUP_015": ["SUP_014", "SUP_016"], "SUP_011": ["SUP_012", "SUP_013", "SUP_014", "SUP_010"], "CON_001": ["CON_003", "CON_004", "CON_005", "CON_008", "CON_009"], "DRO_007": ["DRO_008"], "GAU_017": ["GAU_016"], "GAU_029": ["GAU_031", "GAU_032"], "VOL_011": ["GAU_019"],
            "SIE_006_01": ["DIS_056", "DIS_064", "DIS_072", "DIS_073", "DIS_080", "DIS_082", "DIS_083", "DIS_084", "SIE_003_02", "SIE_012_01", "SIE_006_02"], "SIE_006_02": ["SIE_012_02", "SIE_003_01", "SIE_006_01"],
            **{a % n: [b % n for b in ("SIE_017_%s", "SIE_018_%s", "SIE_019_%s", "SIE_020_%s", "SIE_022_%s")] for n in ("01", "02") for a in ("SIE_023_%s", "SIE_023_%s_MASQUE")}}      # ailettes, masque et coupelle font la même chose


def entrees(O, D, lo, hi):
    """rayons x boîtes : distance d'entrée, infini si raté"""
    D = np.where(np.abs(D) < 1e-12, 1e-12, D)[:, None]; a, b = (lo[None] - O[:, None]) / D, (hi[None] - O[:, None]) / D; e, s = np.minimum(a, b).max(2), np.maximum(a, b).min(2); return np.where((e <= s) & (e > 0), e, np.inf)


class Cherche:
    def __init__(s, dossier=None): s.p = boites.Poste(dossier, prises=False); s.c = boites.Controle(s.p); s.nom = {c: s.p.g.N[i]["name"] for c, i in s.p.noeud_de.items()}; s.comp = {v: k for k, v in s.nom.items()}

    def rayons(s, noeud, victimes):
        """regards vers la commande gênante (elle doit répondre) et vers ses voisines (elle ne doit pas les prendre)"""
        p, c = s.p, s.c; g = s.comp[noeud]; i = p.g.nom[noeud]; c.brut = []; c.regarde(g, voisins=False); siens = c.brut; autres = []; R0 = np.eye(4); R0[:3, :3] = p.monde_repos(i)[:3, :3].T
        for v in victimes: c.brut = []; c.regarde(s.comp[v], seuls={g}); autres += [r for r in c.brut if r["voisine"] is None or g in r["voisine"]]
        c.brut = None; S, A = [], []; al = np.random.default_rng(3)
        for L, R in ((siens, S), (autres, A)):
            for r in L:
                e = {**p.usuel, **r["position"]}
                if r["voisine"]: e.update(r["voisine"][g])
                I = np.linalg.inv(p.pose(e)[i] @ R0); k = np.unique(np.r_[r["im"], al.permutation(len(r["d"]))[:RAYONS]]); D = r["d"][k] @ I[:3, :3].T; O = np.broadcast_to(I[:3, :3] @ r["o"] + I[:3, 3], D.shape)
                R.append(dict(O=O, D=D, mien=r["mien"][k], autres=np.min([x[k] for q, x in r["autres"].items() if q != g] or [np.full(len(k), np.inf)], axis=0), qui=s.nom[r["c"]], im=int(np.where(k == r["im"])[0][0])))
        return S, A

    def note(s, S, A, lo, hi):
        O = np.concatenate([r["O"] for r in S + A]); D = np.concatenate([r["D"] for r in S + A]); E = entrees(O, D, lo, hi); n = np.cumsum([0] + [len(r["D"]) for r in S + A]); P, C, V, VC = [], [], [], []
        for k, r in enumerate(S + A):
            e = E[n[k]:n[k + 1]]
            if k < len(S): x = e < np.minimum(r["autres"], 1e9)[:, None]; P.append(x.mean(0)); C.append(x[r["im"]])
            else: x = e < r["mien"][:, None] - 1e-6; V.append(x.mean(0)); VC.append(x[r["im"]])
        P, C = np.array(P), np.array(C); V, VC = (np.array(V), np.array(VC)) if V else (np.zeros((1, len(lo))), np.zeros((1, len(lo)), bool)); m, vol, cv = P.mean(0), V.max(0), VC.sum(0)
        return np.array([m + .5 * P.min(0) + .7 * C.mean(0) - 5 * np.maximum(vol - .12, 0) - 1.5 * V.mean(0) - .5 * cv, m, P.min(0), C.mean(0), vol, cv])

    def boite(s, noeud, victimes, n=6):
        t = time.time(); S, A = s.rayons(noeud, victimes); i = s.p.g.nom[noeud]; V = s.p.maille[i].reshape(-1, 3) @ s.p.monde_repos(i)[:3, :3].T; a, b = V.min(0), V.max(0); G = [np.linspace(a[k], b[k], n + 1) for k in range(3)]; entier = s.note(S, A, a[None], b[None])[:, 0]
        for tour in range(3):
            L = [[(x, y) for x, y in itertools.combinations(g, 2) if y - x > min(.004, .9 * (b - a)[q])] for q, g in enumerate(G)]; X = list(itertools.product(*L)); lo = np.array([[u[0] for u in x] for x in X]); hi = np.array([[u[1] for u in x] for x in X]); N = np.concatenate([s.note(S, A, lo[k:k + 1500], hi[k:k + 1500]) for k in range(0, len(lo), 1500)], axis=1); k = int(np.argmax(N[0])); pas = (b - a) / n / 2 ** (tour + 1)
            G = [np.unique(np.clip(np.r_[lo[k][q] + np.arange(-1, 2) * pas[q], hi[k][q] + np.arange(-1, 2) * pas[q]], a[q], b[q])) for q in range(3)]
        r = N[:, k]; print("%-17s %4.0f s, %3d+%3d regards ; répond %3.0f %% (pire %3.0f, centre %3.0f) ; vole au pire %3.0f %%, %d centres (boîte entière : %3.0f %%, %d centres)\n      %s à %s mm, dans %s à %s" % (noeud, time.time() - t, len(S), len(A), *(100 * x for x in r[1:5]), r[5], 100 * entier[4], entier[5], *(np.round(x * 1000, 1) for x in (lo[k], hi[k], a, b)))); sys.stdout.flush()
        return dict(parent=noeud, mini=lo[k].tolist(), maxi=hi[k].tolist(), note=r.tolist(), entiere=[a.tolist(), b.tolist()])


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--export", default=""); a.add_argument("--duree", type=float, default=80); a.add_argument("noeuds", nargs="*"); a = a.parse_args(); t = time.time(); f = ICI + "essai/prises_cherchees.json"; F = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    c = Cherche(a.export and a.export.rstrip("/") + "/model/" or None)
    for n in a.noeuds or [x for x in GENANTES if x not in F]:
        if time.time() - t > a.duree: print("pause avant", n); break
        F[n] = c.boite(n, GENANTES[n]); json.dump(F, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

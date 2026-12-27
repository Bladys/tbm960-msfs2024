# -*- coding: utf-8 -*-
"""Mesures du moteur et du capot exportes, capot ouvert, sur 36 photos simulees prises a 1,2 et 1,5 metre des deux cotes : part presque noire, plus petite valeur, remplissage des planches, finesse, pixels partages par des pieces eloignees, faces vues de dos,
triangles et sommets par niveau.   python bilan_moteur.py <dossier model> <dossier texture> [sortie.json] [titre]      (numpy, Pillow ; ni Blender ni carte graphique)"""
import sys, os, json, math, subprocess, tempfile
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(os.path.dirname(ICI), "avion", "src"); sys.path.insert(0, S)
import numpy as np
from PIL import Image
from gltf_np import Modele
Image.MAX_IMAGE_PIXELS = None; IN = .0254; A_S = -3.85; FAMILLES = ("MOTEUR", "ALENTOUR", "CAPOT", "CAPOT_INT"); COTE = 560; TMP = os.path.join(os.path.dirname(ICI), "essais", "chaine_moteur"); os.makedirs(TMP, exist_ok=True)


def V(x, y, s): return np.array([x, y, A_S - s]) * IN


def cameras():
    L = []
    for c in (1, -1):
        for az in (-60, -35, -12, 12, 35, 60):
            for el, d in ((-8, 60), (12, 48), (35, 60)):
                a, e = math.radians(az), math.radians(el); q = V(c * 9, 2.5, 52 - 6 * math.sin(a)); v = np.array([c * math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]); o = q + d * IN * v; r = np.cross(-v, (0, 1.0, 0)); r /= np.linalg.norm(r); L.append(np.r_[o, -v, r, .52])
    return np.array(L, np.float32)


def uv_de(d, p):
    if "TEXCOORD_0" not in p["attributes"]: return np.zeros((d.j["accessors"][p["attributes"]["POSITION"]]["count"], 2))
    a = d.j["accessors"][p["attributes"]["TEXCOORD_0"]]; v = d.j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); ct = {5126: np.float32, 5123: np.uint16, 5131: np.float16, 5122: np.int16}[a["componentType"]]; q = np.frombuffer(d.b, ct, a["count"] * 2, o).reshape(-1, 2)
    return (q.view(np.float16) if ct is np.uint16 and not a.get("normalized") else q / 65535. if ct is np.uint16 else q).astype(float)


def charge(modele, ouvert=True, niveau=0):
    """[dict(module, noeud, mat, X (n,3,3) m, U (n,3,2), deux)]"""
    L = []
    for m in ("MOTEUR", "CAPOT"):
        d = Modele(os.path.join(modele, "TBM960_%s_LOD%d.gltf" % (m, niveau))); t = {"CAPOT_PORTE_G": 3.34, "CAPOT_PORTE_D": 3.34} if m == "CAPOT" and ouvert else None
        for n, (i, k), ma, X, I in d.morceaux(t):
            if n.startswith("MOTEUR_PUITS") or "COLLISION" in ma.get("name", ""): continue
            p = d.j["meshes"][d.N[i]["mesh"]]["primitives"][k]; U = uv_de(d, p); L.append(dict(module=m, noeud=n, mat=ma.get("name", ""), X=X[I], U=U[I], deux=ma.get("doubleSided", False), trou=ma.get("alphaMode") == "MASK"))
    return L


def pixels(X, drap, C, cote):
    t = os.path.join(TMP, "bilan_%d" % os.getpid()); open(t + ".tri", "wb").write(np.int32(len(X)).tobytes() + np.ascontiguousarray(X, np.float32).tobytes()); np.asarray(drap, np.uint8).tofile(t + ".drap"); open(t + ".cam", "wb").write(np.int32(len(C)).tobytes() + C.tobytes())
    r = subprocess.run([os.path.join(S, "rayons_moteur.exe"), "vues", t + ".tri", t + ".drap", t + ".s", t + ".cam", str(cote), "6"], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr; z = np.fromfile(t + ".s", np.int32)
    for e in (".tri", ".drap", ".cam", ".s", ".s.cam", ".s.trou"):
        if os.path.exists(t + e): os.remove(t + e)
    return z


def points(X, drap, C, cote):
    """triangle et place dans le triangle (3 parts) de chaque pixel couvert des photos C"""
    t = os.path.join(TMP, "bilan_%d" % os.getpid()); open(t + ".tri", "wb").write(np.int32(len(X)).tobytes() + np.ascontiguousarray(X, np.float32).tobytes()); np.asarray(drap, np.uint8).tofile(t + ".drap"); open(t + ".cam", "wb").write(np.int32(len(C)).tobytes() + C.tobytes())
    r = subprocess.run([os.path.join(S, "rayons_moteur.exe"), "photos", t + ".tri", t + ".drap", t + ".s", t + ".cam", str(cote), "6", "1"], capture_output=True, text=True, encoding="cp850"); assert r.returncode == 0, r.stdout + r.stderr; z = np.fromfile(t + ".s", np.float32).reshape(-1, 4); z = z[z[:, 0] >= 0]
    for e in (".tri", ".drap", ".cam", ".s"): os.remove(t + e)
    return z[:, 0].astype(int), np.c_[1 - z[:, 1] - z[:, 2], z[:, 1], z[:, 2]].astype(float)


def fond(s=71.4):
    """a la place du fuselage : un disque derriere la cloison pare-feu"""
    t = np.arange(48) / 48 * 2 * math.pi; P = np.stack([25.2 * np.cos(t), -4 + 20.5 * np.sin(t), np.full(48, A_S - s)], 1) * IN; return np.stack([np.tile(V(0, -4, s), (48, 1)), P, np.roll(P, -1, 0)], 1)


def tirage(h, n): r = h.random((n, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r); return np.c_[1 - r.sum(1), r]


def mesure(modele, texture, titre=""):
    L = charge(modele); X = np.concatenate([p["X"] for p in L]); U = np.concatenate([p["U"] for p in L]); de = np.repeat(np.arange(len(L)), [len(p["X"]) for p in L]); fam = np.array([(p["mat"][7:] if p["mat"].startswith("TBM960_") else p["mat"]) for p in L]); fam = np.array([next((f for f in sorted(FAMILLES + ("GAUFRE", "TAMIS"), key=len, reverse=True) if m.startswith(f)), m) for m in fam]); f_ = fam[de]; C = cameras(); h = np.random.default_rng(1)
    deux = np.array([p["deux"] for p in L])[de]; trou = np.array([p["trou"] for p in L])[de]; TP, BP = points(X, np.where(deux, 1, 0) | np.where(trou, 2, 0), C, COTE); W = np.bincount(TP, minlength=len(X)); D = pixels(np.concatenate([X, X[:, ::-1], fond()]), np.r_[np.where(trou, 2, 0), np.where(trou | deux, 2, 4), np.ones(48, int)].astype(np.uint8), C, 300); dos = D[len(X):2 * len(X)].sum() / max(1, D.sum()); R = dict(titre=titre, pixels=int(W.sum()), dos_pour_cent=round(100 * float(dos), 3))
    for f in FAMILLES:
        q = np.nonzero(f_ == f)[0]
        if not len(q): continue
        im = {}
        for s in ("ALBD", "COMP", "NORM"):
            fi = os.path.join(texture, "TBM960_%s_%s.png" % (f, s)); im[s] = Image.open(fi).size[0] if os.path.exists(fi) else 0
        A = np.asarray(Image.open(os.path.join(texture, "TBM960_%s_COMP.png" % f)).convert("RGB")); n = A.shape[0]; w = W[q]; v = w > 0; k = f_[TP] == f; T, B = TP[k], BP[k]; P = np.ones(len(T)); u = np.einsum("nk,nkc->nc", B, U[T]); a = A[(u[:, 1] * n).astype(int).clip(0, n - 1), (u[:, 0] * n).astype(int).clip(0, n - 1), 0] / 255.; ao = np.clip((a - .12) / .88, 0, 1)
        a3 = np.linalg.norm(np.cross(X[q][:, 1] - X[q][:, 0], X[q][:, 2] - X[q][:, 0]), axis=1) / 2; e1, e2 = U[q][:, 1] - U[q][:, 0], U[q][:, 2] - U[q][:, 0]; au = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2; ppm = np.sqrt(au / np.maximum(a3, 1e-14)) * im["ALBD"] / 1000; o = np.argsort(ppm[v]); c = np.cumsum(w[v][o]); d = [float(ppm[v][o][np.searchsorted(c, x * c[-1])]) for x in (.1, .5, .9)]
        g = 2048; cel = au * g * g; nb = (np.ceil(cel * 1.6) + 2).astype(int); lo, hi = np.full((g * g, 3), 9., np.float32), np.full((g * g, 3), -9., np.float32); occ = np.zeros(g * g, bool); s = np.cumsum(nb); b = 0
        while b < len(q):                                                       # chaque triangle pose ses points : emprise dans l'avion de tout ce qui utilise un pixel
            e = max(b + 1, int(np.searchsorted(s, (s[b - 1] if b else 0) + 3000000))); t = np.repeat(np.arange(b, e), nb[b:e]); Bt = tirage(h, len(t)); y = np.einsum("nk,nkc->nc", Bt, U[q[t]]); z = np.einsum("nk,nkc->nc", Bt, X[q[t]]).astype(np.float32); i = (y[:, 1] * g).astype(int).clip(0, g - 1) * g + (y[:, 0] * g).astype(int).clip(0, g - 1); occ[i] = True; j = np.nonzero(w[t] > 0)[0]
            for m in range(3): np.minimum.at(lo[:, m], i[j], z[j, m]); np.maximum.at(hi[:, m], i[j], z[j, m])
            b = e
        part = np.linalg.norm(np.maximum(hi - lo, 0), axis=1) > 1.5 * IN; pa = part[(u[:, 1] * g).astype(int).clip(0, g - 1) * g + (u[:, 0] * g).astype(int).clip(0, g - 1)]
        R[f] = dict(tailles=im, sombre_005=round(100 * float((P * (ao < .05)).sum() / P.sum()), 2), sombre_015=round(100 * float((P * (ao < .148)).sum() / P.sum()), 2), ao_min=round(float(ao.min()), 3), ao_1pc=round(float(np.percentile(np.repeat(ao, 1), 1)), 3), ao_median=round(float(np.median(ao)), 3), px_mm=[round(x, 2) for x in d], rempli=round(100 * float(occ.mean()), 1), partages=round(100 * float((P * pa).sum() / P.sum()), 1), part_image=round(100 * float(w.sum() / W.sum()), 1))
    N = []
    for m in ("MOTEUR", "CAPOT"):
        for l in range(6):
            f = os.path.join(modele, "TBM960_%s_LOD%d.gltf" % (m, l))
            if not os.path.exists(f): break
            j = json.load(open(f, encoding="utf-8")); no = {}
            for x in j["nodes"]:
                if "mesh" in x: p = j["meshes"][x["mesh"]]["primitives"]; no[x["name"]] = (sum(j["accessors"][y["indices"]]["count"] // 3 for y in p), sum(j["accessors"][y["attributes"]["POSITION"]]["count"] for y in p))
            N.append(dict(modele=m, niveau=l, triangles=sum(t for t, _ in no.values()), sommets=sum(s for _, s in no.values()), plus_gros=max((s, n) for n, (_, s) in no.items()), puits=sum(t for n, (t, _) in no.items() if n.startswith("MOTEUR_PUITS"))))
    R["niveaux"] = N; return R


def montre(R):
    print("%s : %d pixels, %.2f %% de faces vues de dos" % (R["titre"], R["pixels"], R["dos_pour_cent"]))
    for f in FAMILLES:
        if f in R: r = R[f]; print("  %-10s %4.1f %% de l'image, planches %s : AO < 0,05 : %5.2f %%, < 0,15 : %5.2f %%, min %.3f, mediane %.2f ; %s px/mm (10, 50, 90 %%) ; rempli %.1f %% ; pixels partages par des pieces eloignees %.1f %%" % (f, r["part_image"], "/".join(str(r["tailles"][s]) for s in ("ALBD", "COMP", "NORM")), r["sombre_005"], r["sombre_015"], r["ao_min"], r["ao_median"], " ".join(str(x) for x in r["px_mm"]), r["rempli"], r["partages"]))
    for n in R["niveaux"]: print("  %-7s niveau %d : %7d triangles, %7d sommets (%.2f par triangle), plus gros maillage %6d (%s), puits %d" % (n["modele"], n["niveau"], n["triangles"], n["sommets"], n["sommets"] / max(1, n["triangles"]), n["plus_gros"][0], n["plus_gros"][1], n["puits"]))


if __name__ == "__main__":
    R = mesure(sys.argv[1], sys.argv[2], sys.argv[4] if len(sys.argv) > 4 else os.path.basename(os.path.dirname(os.path.abspath(sys.argv[1])))); montre(R)
    if len(sys.argv) > 3 and sys.argv[3] != "-": json.dump(R, open(sys.argv[3], "w", encoding="utf-8"), indent=1, ensure_ascii=False)

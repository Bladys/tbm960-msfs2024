# -*- coding: utf-8 -*-
"""Branche la tablette Raystudio dans une copie du projet (24/12/2026). Se relance sans risque : ce qui est deja fait est laisse tel quel. A lancer jeu ferme, avant paquet.py.
python integre_tablette.py <avion/projet> [sec] [ecran=<dossier de la page>]
 1. modeles, comportement et textures du module -> <projet>/model et <projet>/texture
 2. fente du logement percee dans le fond du creux de la planche : TBM960_FUSELAGE_LOD0 et LOD1, maillage CABINE_MESH
 3. module attachments/Rays/TBM960_Tablette : panel.cfg
 4. piece accrochee au modele interieur, dans le fichier attached_objects.cfg de chaque preset
 5. vue TABLETTE dans cameras.cfg
 6. avion/src/paquet.py : module Tablette
 7. page de l'ecran : dossier Copys et groupe TBM960_Tablette de la definition du paquet
 8. rappel des variables a garder d'un vol a l'autre (systems.cfg)
sec : montre ce qui serait ecrit, sans rien ecrire."""
import json, os, re, shutil, sys
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__)); SORTIE = os.path.join(ICI, "sortie"); PROJET = os.path.abspath(sys.argv[1]); SEC = "sec" in sys.argv[2:]
ECRAN = next((os.path.abspath(a[6:]) for a in sys.argv[2:] if a.startswith("ecran=")), os.path.join(ICI, "ecran")); NOM = "TBM960_TABLETTE"
RACINE = os.path.join(PROJET, "paquet", "PackageSources", "SimObjects", "Airplanes", "Rays_TBM960_Nez"); MODELE = os.path.join(PROJET, "model"); PAGE = "TBM960_Tablette.html"
TYPES = {5123: np.dtype("<u2"), 5125: np.dtype("<u4"), 5126: np.dtype("<f4")}; TAILLE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
lis = lambda p: open(p, encoding="utf-8", newline="").read()
fin_de_ligne = lambda t: "\r\n" if "\r\n" in t else "\n"
croix = lambda a, b: float(a[0] * b[1] - a[1] * b[0])


def ecris(p, t):
    """ecriture en deux temps : le fichier d'origine n'est jamais ouvert en ecriture (certains sont partages par un lien physique avec une sauvegarde)"""
    b = t if isinstance(t, bytes) else t.encode("utf-8"); r = os.path.relpath(p, os.path.dirname(PROJET))
    if os.path.exists(p) and open(p, "rb").read() == b: print("  deja fait ", r); return False
    if SEC: print("  (essai)   ", r, len(b)); return True
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p + ".neuf", "wb").write(b); os.replace(p + ".neuf", p); print("  ecrit     ", r); return True


def valeurs(j, b, a):
    A = j["accessors"][a]; v = j["bufferViews"][A["bufferView"]]; k = TAILLE[A["type"]]; assert "byteStride" not in v or v["byteStride"] == k * TYPES[A["componentType"]].itemsize, "donnees entrelacees"
    x = np.frombuffer(b, TYPES[A["componentType"]], A["count"] * k, v.get("byteOffset", 0) + A.get("byteOffset", 0)); return x.reshape(-1, k) if k > 1 else x


def rotation_porte(f, noeud, anim):
    j = json.load(open(f, encoding="utf-8")); b = open(os.path.join(os.path.dirname(f), j["buffers"][0]["uri"]), "rb").read(); i = next(k for k, n in enumerate(j["nodes"]) if n["name"] == noeud); a = next(a for a in j["animations"] if a["name"] == anim)
    s = next(a["samplers"][c["sampler"]] for c in a["channels"] if c["target"] == {"node": i, "path": "rotation"}); return np.array(j["nodes"][i]["translation"], float), valeurs(j, b, s["input"]), valeurs(j, b, s["output"])


# ------------------------------------------------------------------ fente du logement
def anneau(ext, trou):
    """triangles entre un contour convexe et un trou convexe, tous deux dans le sens direct. ext puis trou : numeros 0..n-1 et n..n+m-1"""
    n, m = len(ext), len(trou); c = trou.mean(0); T = []; an = lambda p: np.arctan2(*(p - c)[::-1]) % (2 * np.pi)
    i0 = min(range(n), key=lambda i: an(ext[i])); k0 = min(range(m), key=lambda k: an(trou[k])); i = k = 0
    angle = lambda P, o, q: an(P[(o + q) % len(P)]) + (2 * np.pi if q == len(P) else 0)
    while i < n or k < m:
        a, b = (i0 + i) % n, n + (k0 + k) % m
        if k == m or (i < n and angle(ext, i0, i + 1) <= angle(trou, k0, k + 1)): T.append((a, (i0 + i + 1) % n, b)); i += 1
        else: T.append((a, n + (k0 + k + 1) % m, b)); k += 1
    return np.array(T)


def perce(f, g):
    """perce la fente dans le fond du creux ; rend (json, octets) ou None si elle y est deja"""
    j = json.load(open(f, encoding="utf-8")); b = open(os.path.join(os.path.dirname(f), j["buffers"][0]["uri"]), "rb").read(); no = next(n for n in j["nodes"] if n["name"] == "CABINE_MESH"); assert not {"translation", "rotation", "scale", "matrix"} & set(no) and not any(j["nodes"].index(no) in n.get("children", []) and {"translation", "rotation", "scale", "matrix"} & set(n) for n in j["nodes"])
    p = next(p for p in j["meshes"][no["mesh"]]["primitives"] if j["materials"][p["material"]]["name"] == "TBM960_CABINE"); assert set(p["attributes"]) == {"POSITION", "NORMAL", "TEXCOORD_0"}
    X, N, U = [valeurs(j, b, p["attributes"][k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0")]; I = valeurs(j, b, p["indices"]); F = I.reshape(-1, 3); x0, x1, y0, y1 = g["fente"]; C = X[F]
    plan = (np.abs(C[..., 2] - g["fond"]) < 3e-4).all(1) & (N[F][..., 2] < -.999).all(1); D = C[..., :2]; k = np.flatnonzero(plan & (D[..., 0].min(1) < x1) & (D[..., 0].max(1) > x0) & (D[..., 1].min(1) < y1) & (D[..., 1].max(1) > y0))
    aire = lambda P: .5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])); H = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
    milieu = np.array([(x0 + x1) / 2, (y0 + y1) / 2]); s = lambda a, c: (c[..., 0] - a[..., 0]) * (milieu[1] - a[..., 1]) - (c[..., 1] - a[..., 1]) * (milieu[0] - a[..., 0]); q = D[k].astype(float); w = np.stack([s(q[:, i], q[:, (i + 1) % 3]) for i in range(3)], 1) if len(k) else np.zeros((0, 3))
    if not ((w >= 0).all(1) | (w <= 0).all(1)).any(): return None                  # plus de matiere au milieu de la fente : deja percee
    # contour du fond du creux, sommets reunis par leur position
    cle = {}; ordre = []
    for v in F[k].ravel():
        c = tuple(np.round(X[v, :2].astype(float), 5))
        if c not in cle: cle[c] = len(ordre); ordre.append(int(v))
    R = [[cle[tuple(np.round(X[v, :2].astype(float), 5))] for v in t] for t in F[k]]; bords = {(t[i], t[(i + 1) % 3]) for t in R for i in range(3)}; bords = {e for e in bords if e[::-1] not in bords}; suite = dict(bords); assert len(suite) == len(bords) == len(ordre), "fond du creux inattendu : %d bords, %d sommets" % (len(bords), len(ordre))
    L = [next(iter(suite))]
    while suite[L[-1]] != L[0]: L.append(suite[L[-1]])
    assert len(L) == len(ordre); P = X[[ordre[i] for i in L], :2].astype(float); sens = np.sign(aire(P))
    if sens < 0: L = L[::-1]; P = P[::-1]
    tour = [croix(P[(i + 1) % len(P)] - P[i], P[(i + 2) % len(P)] - P[(i + 1) % len(P)]) for i in range(len(P))]; assert min(tour) > -1e-9, "contour non convexe"
    dedans = min(float(croix(P[(i + 1) % len(P)] - P[i], h - P[i]) / np.linalg.norm(P[(i + 1) % len(P)] - P[i])) for i in range(len(P)) for h in H); assert dedans > .002, "la fente sort du fond du creux : %.4f" % dedans
    T = anneau(P, H); Q = np.r_[P, H]; S = np.array([aire(Q[t]) for t in T]); assert (S > 0).all() and abs(S.sum() - aire(P) + aire(H)) < 1e-9, "anneau mal ferme"
    A_ = np.c_[P, np.ones(len(P))]; co, *_ = np.linalg.lstsq(A_, U[[ordre[i] for i in L]].astype(float), rcond=None); e = np.abs(A_ @ co - U[[ordre[i] for i in L]]).max(); assert e < 2e-4, "texture du fond non affine : %.5f" % e
    n0 = len(X); num = np.array([ordre[i] for i in L] + list(range(n0, n0 + 4))); T = num[T if sens > 0 else T[:, ::-1]]; garde = np.ones(len(F), bool); garde[k] = False; assert n0 + 4 < (65535 if I.dtype == TYPES[5123] else 2 ** 31)
    neuf = {p["attributes"]["POSITION"]: np.r_[X, np.c_[H, np.full(4, X[ordre, 2].mean())].astype("<f4")], p["attributes"]["NORMAL"]: np.r_[N, np.tile(N[ordre].mean(0) / np.linalg.norm(N[ordre].mean(0)), (4, 1)).astype("<f4")], p["attributes"]["TEXCOORD_0"]: np.r_[U, (np.c_[H, np.ones(4)] @ co).astype("<f4")], p["indices"]: np.r_[F[garde], T.astype(I.dtype)].ravel()}
    n = np.cross(neuf[p["attributes"]["POSITION"]][T[:, 1]] - neuf[p["attributes"]["POSITION"]][T[:, 0]], neuf[p["attributes"]["POSITION"]][T[:, 2]] - neuf[p["attributes"]["POSITION"]][T[:, 0]]); assert (n[:, 2] < 0).all(), "faces a l'envers"
    # donnees rangees de nouveau l'une derriere l'autre, dans le meme ordre
    vue = {j["accessors"][a]["bufferView"]: x for a, x in neuf.items()}; assert all(sum(A.get("bufferView") == v for A in j["accessors"]) == 1 for v in vue) and len(vue) == 4; o = bytearray()
    for v in sorted(range(len(j["bufferViews"])), key=lambda v: j["bufferViews"][v].get("byteOffset", 0)):
        V = j["bufferViews"][v]; x = np.ascontiguousarray(vue[v]).tobytes() if v in vue else b[V.get("byteOffset", 0):V.get("byteOffset", 0) + V["byteLength"]]
        while len(o) % 4: o.append(0)
        V["byteOffset"], V["byteLength"] = len(o), len(x); o += x
    while len(o) % 4: o.append(0)
    for a, x in neuf.items(): j["accessors"][a]["count"] = len(x)
    j["buffers"][0]["byteLength"] = len(o); print("  %s : %d triangles du fond remplaces par %d autour de la fente de %.1f x %.1f mm" % (os.path.basename(f), len(k), len(T), 1000 * (x1 - x0), 1000 * (y1 - y0))); return j, bytes(o)


def main():
    assert os.path.isdir(RACINE) and os.path.isdir(MODELE), PROJET; g = json.load(open(os.path.join(SORTIE, "config", "logement.json"), encoding="utf-8"))
    # ---------------------------------------------- controles avant toute ecriture
    M = sorted(f for f in os.listdir(os.path.join(SORTIE, "model")) if f.startswith(NOM)); assert len(M) == 9, M; L = lambda f, q: os.path.join(f, "TBM960_FUSELAGE_LOD%d.gltf" % q)
    for q in range(4):
        a, b = rotation_porte(os.path.join(SORTIE, "model", "%s_LOD%d.gltf" % (NOM, q)), "TAB_PORTE", "TAB_PORTE"), rotation_porte(L(MODELE, 0), "PORTE_PILOTE", "PORTE_PILOTE")
        assert all(x.shape == y.shape and np.abs(x - y).max() < 1e-5 for x, y in zip(a, b)), "la porte pilote du projet a change : refaire le module avec tablette/src/fabrique_tablette.py"
    print("la tablette tourne comme la porte pilote du projet : pivot et %d cles identiques" % len(a[1])); trous = {q: perce(L(MODELE, q), g) for q in (0, 1)}
    # ---------------------------------------------- 1
    print("1. modeles et textures")
    for f in M: ecris(os.path.join(MODELE, f), open(os.path.join(SORTIE, "model", f), "rb").read())
    for f in sorted(os.listdir(os.path.join(SORTIE, "texture"))): ecris(os.path.join(PROJET, "texture", f), open(os.path.join(SORTIE, "texture", f), "rb").read())
    print("2. fente du logement")
    for q, r in trous.items():
        if r is None: print("  deja fait  ", os.path.basename(L(MODELE, q))); continue
        ecris(L(MODELE, q)[:-5] + ".bin", r[1]); ecris(L(MODELE, q), json.dumps(r[0], ensure_ascii=False, separators=(",", ":")))
    print("3. module"); ecris(os.path.join(RACINE, "attachments", "Rays", "TBM960_Tablette", "panel", "panel.cfg"), lis(os.path.join(SORTIE, "panel", "panel.cfg")))
    print("4. piece accrochee a l'avion"); E = lis(os.path.join(SORTIE, "config", "attached_objects_extrait.cfg"))
    for d in sorted(os.listdir(os.path.join(RACINE, "presets", "Rays"))):
        p = os.path.join(RACINE, "presets", "Rays", d, "config", "attached_objects.cfg")
        if not os.path.exists(p): continue
        t = lis(p); nl = fin_de_ligne(t)
        if 'alias="%s"' % NOM in t: print("  deja fait  ", d); continue
        n = sorted(int(x) for x in re.findall(r"(?m)^\[SIM_ATTACHMENT\.(\d+)\]", t)); assert n == list(range(len(n))), n; ecris(p, t.rstrip() + nl + nl + re.sub(r"\[SIM_ATTACHMENT\.\d+\]", "[SIM_ATTACHMENT.%d]" % len(n), E).strip().replace("\n", nl) + nl)
    print("5. camera"); p = os.path.join(RACINE, "common", "config", "cameras.cfg"); t = lis(p); nl = fin_de_ligne(t); E = lis(os.path.join(SORTIE, "config", "cameras_tablette_extrait.cfg"))
    m = next((m for m in re.finditer(r"(?ms)^\[CAMERADEFINITION\.(\d+)\].*?(?=^\[|\Z)", t) if "INSTRUMENT_TABLETTE" in m.group(0)), None)
    if m:                                                                          # vue deja la : remise a jour si la tablette a change de place
        neuf = re.sub(r"\[CAMERADEFINITION\.\d+\]", "[CAMERADEFINITION.%s]" % m.group(1), E[E.index("[CAMERADEFINITION"):]).strip().replace("\n", nl) + nl; fin = m.group(0)[len(m.group(0).rstrip()):]
        if m.group(0).rstrip() == neuf.rstrip(): print("  deja fait  ", "cameras.cfg")
        else: ecris(p, t[:m.start()] + neuf.rstrip() + fin + t[m.end():])
    else:
        assert "eyepoint = %s" % g["oeil"] in t.replace("  ", " "), "l'oeil a change : la vue est a recalculer (fabrique_tablette.py)"; n = sorted(int(x) for x in re.findall(r"(?m)^\[CAMERADEFINITION\.(\d+)\]", t)); assert n == list(range(len(n))), n
        ecris(p, t.rstrip() + nl + nl + re.sub(r"\[CAMERADEFINITION\.\d+\]", "[CAMERADEFINITION.%d]" % len(n), E).strip().replace("\n", nl) + nl)
    print("6. paquet.py"); p = os.path.join(os.path.dirname(PROJET), "src", "paquet.py"); t = lis(p); a = '("Poste", "POSTE"))'; b = '("Poste", "POSTE"), ("Tablette", "TABLETTE"))'
    if b in t: print("  deja fait  ", "paquet.py")
    else: assert t.count(a) == 1, "liste des modules introuvable dans paquet.py"; t = t.replace(a, b); compile(t, p, "exec"); ecris(p, t)
    print("7. page de l'ecran"); F = sorted(f for f in os.listdir(ECRAN) if os.path.isfile(os.path.join(ECRAN, f)) and f.lower().endswith((".html", ".css", ".js", ".png", ".jpg", ".svg", ".ttf", ".woff2", ".json"))) if os.path.isdir(ECRAN) else []
    if PAGE not in F: print("  ABSENTE :", PAGE, "n'est pas dans", ECRAN, ": la vitre restera noire et paquet.py le signalera")
    else:
        N = [d for d in os.listdir(os.path.join(PROJET, "paquet", "PackageSources", "Copys"))]; assert len(N) == 1, N
        for f in F: ecris(os.path.join(PROJET, "paquet", "PackageSources", "Copys", N[0], "Tablette", f), open(os.path.join(ECRAN, f), "rb").read())
        p = os.path.join(PROJET, "paquet", "PackageDefinitions", N[0] + ".xml"); t = lis(p); nl = fin_de_ligne(t)
        if '<AssetGroup Name="TBM960_Tablette">' in t: print("  deja fait  ", os.path.basename(p))
        else:
            m = re.search(r'(?s)[ \t]*<AssetGroup Name="TBM960_Ecran">.*?</AssetGroup>[ \t]*(\r?\n)', t); assert m and m.group(0).count("Ecran") == 3, "groupe TBM960_Ecran introuvable"; ecris(p, t[:m.end()] + m.group(0).replace("Ecran", "Tablette") + t[m.end():])
    print("8. variables"); t = lis(os.path.join(RACINE, "common", "config", "systems.cfg")); v = [x for x in ("TBM960_TAB_VISIBLE", "TBM960_TAB_ALLUMEE", "TBM960_TAB_LUM") if x not in t]
    print("  gardees d'un vol a l'autre : deja declarees" if not v else "  A DECLARER dans [LocalVars_EX1] de systems.cfg, avec leur valeur de depart : %s (voir sortie/config/variables_extrait.cfg). Sans cela la tablette est rangee et eteinte au premier chargement" % ", ".join(v))
    print("termine" + (" (essai a blanc, rien n'est ecrit)" if SEC else ""))


if __name__ == "__main__": main()

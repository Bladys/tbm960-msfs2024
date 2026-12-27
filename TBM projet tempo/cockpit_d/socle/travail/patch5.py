p = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/jeu.py"; s = open(p, encoding="utf-8").read()
i = s.index("def dernier(X):"); j = s.index("# ------------------------------------------------------------------ ecriture")
neuf = '''def reduite(nom, n=512):
    """Carte de couleur reduite a n x n (valeurs sRVB 0..1), lignes du haut vers le bas."""
    f = os.path.join(JEU, "texture", nom + "_ALBD.png")
    if not os.path.exists(f): return None
    im = bpy.data.images.load(f, check_existing=False); im.scale(n, n); a = np.zeros(n * n * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(n, n, 4)[::-1, :, :3]


def dernier(X, base="CKP_COQUE", vise=430):
    """Niveau tres leger : une seule maille et une seule matiere. Chaque zone y prend une teinte unie, lue dans la carte de la coque a l'endroit le plus proche de sa couleur moyenne."""
    L = [(m, x) for a in X.values() for m, l in a.prims.items() if m not in ("CKP_GRAVURES", "CKP_VERRE", "CKP_VOYANTS") for x in l]
    if base not in {m for m, _ in L}: base = max({m for m, _ in L}, key=lambda m: sum(len(x[3]) for k, x in L if k == m))
    tot = sum(len(x[3]) for _, x in L); cible = reduite(base); R_ = []; col = {}
    for m in {m for m, _ in L}:
        im = reduite(m); U = np.concatenate([x[2][x[3]].mean(1) for k, x in L if k == m]); col[m] = np.array([.5, .5, .5]) if im is None else im[np.clip((U[:, 1] * len(im)).astype(int), 0, len(im) - 1), np.clip((U[:, 0] * len(im)).astype(int), 0, len(im) - 1)].mean(0)
    for m, x in L:
        r = allege(x, min(1, vise / tot), 200)
        if r is None: continue
        if cible is None: uv = (.5, .5)
        else: k = int(((cible - col[m]) ** 2).sum(2).argmin()); uv = ((k % len(cible) + .5) / len(cible), (k // len(cible) + .5) / len(cible))
        P, N, U, T_ = r; U = np.tile(np.array(uv, np.float32), (len(P), 1)) + np.stack([np.arange(len(P)) % 3 == 1, np.arange(len(P)) % 3 == 2], 1) * 2e-4; R_.append((P, N, U.astype(np.float32), T_))
    n = Noeud("COCKPIT_LOIN", (0, 0, 0)); n.prims[base] = [fond(R_)]; return {"COCKPIT_LOIN": n}


def boite(X): P = np.vstack([x[0] for a in X.values() for L in a.prims.values() for x in L]); return P.min(0), P.max(0)


def plein(X, lo, hi):
    """Le jeu mesure la taille du modele sur son dernier niveau : deux triangles de 0,5 mm aux coins de la boite du niveau 0 lui rendent sa taille."""
    a, b = boite(X)
    if (np.linalg.norm(b - a)) >= .98 * np.linalg.norm(hi - lo): return X
    n = next(iter(X.values())); m = next(iter(n.prims)); c = .0005; V = np.array([lo, lo + (c, 0, 0), lo + (0, c, 0), hi, hi - (c, 0, 0), hi - (0, c, 0)]); uv = n.prims[m][0][2][:1].repeat(6, 0); n.prims[m].append((V, np.tile([0, 0, 1.0], (6, 1)), uv, np.array([[0, 1, 2], [3, 4, 5]]))); return X


# ------------------------------------------------------------------ collisions, occulteur
def collision_planche(X, vise=1400):
    """PANEL_COLLISION : suit les toles de la planche, de la console et du plafond, 0,5 mm derriere leur face, sans les commandes."""
    L = [x for z in ("PLANCHE_CENTRE", "PLANCHE_COTES", "CONSOLE", "PLAFOND") if "COCKPIT_" + z in X for m, l in X["COCKPIT_" + z].prims.items() if m not in ("CKP_GRAVURES", "CKP_VOYANTS", "CKP_VERRE") for x in l]
    if not L: return None
    x = fond(L); r = allege(x, min(1.0, 3 * vise / len(x[3])), 70); r = allege(r, min(1.0, vise / len(r[3])), 70) if r and len(r[3]) > vise else r; return None if r is None else ("PANEL_COLLISION", r[0] - r[1] * .0005, r[1], r[3], "CKP_COLLISION")


def _peau():
    sys.path.append(os.path.join(os.path.dirname(D), "avion", "src", "fuselage")); import surface_fuselage as SF; return SF


def tube_peau(a0, a1, na, th0, th1, nt, d, dedans, bouts=(False, False)):
    """Nappe a d pouces de la peau exterieure (negatif : vers l'interieur), entre deux sections. dedans : faces vers l'interieur."""
    SF = _peau(); A = np.linspace(a0, a1, na); H = np.radians(np.linspace(th0, th1, nt)); G = np.zeros((na, nt, 3)); 
    for i, a in enumerate(A):
        for k, h in enumerate(H): G[i, k] = np.asarray(SF.point(h, a, d), float).reshape(-1)[:3]
    V = G.reshape(-1, 3) * PO; T = [];
    for i in range(na - 1):
        for k in range(nt - 1): p = i * nt + k; T += [(p, p + 1, p + nt + 1), (p, p + nt + 1, p + nt)]
    T = np.array(T); c = V.mean(0); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); axe = V[T].mean(1); axe[:, 2] = 0; axe[:, 1] -= 3 * PO; sens = np.sign((n * axe).sum(1).sum()); T = T[:, ::-1] if (sens > 0) == dedans else T; extra = []
    for q, (b, ligne) in enumerate(zip(bouts, (np.arange(nt), np.arange(nt) + (na - 1) * nt))):
        if b:                                             # ferme une section par un eventail
            k = len(V); V = np.vstack([V, V[ligne].mean(0)]); t = np.array([(k, ligne[i], ligne[i + 1]) for i in range(nt - 1)]); nn = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]).sum(0)[2]; dehors = (nn > 0) == (V[k, 2] > c[2]); extra.append(t if dehors != dedans else t[:, ::-1])
    T = np.vstack([T] + extra); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, T[:, k], n)
    return V, N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None], T


def volumes():
    """WINDSHIELD_COLLISION (faces vers l'interieur, sans plancher ni fond) et occulteur (ferme, faces vers l'exterieur), pris sur la surface exterieure du fuselage, 60 et 25 mm dessous."""
    V, N, T = tube_peau(-152, -106, 9, -100, 100, 17, -2.4, True); W, M_, S = tube_peau(-330, -100, 18, -180, 180, 25, -1.0, False, (True, True)); return [("WINDSHIELD_COLLISION", V, N, T, "CKP_COLLISION"), ("COCKPIT_OCCULTEUR", W, M_, S, "CKP_OCCULTEUR")]


'''
s = s[:i] + neuf + s[j:]
s += '''

def cartes(Z):
    """Copie des cartes : zones, gravures, voyants."""
    d = os.path.join(JEU, "texture"); os.makedirs(d, exist_ok=True); L = [(os.path.join(D, "zones", z, "sortie", "texture"), "%s_%s.png" % (ZONES[z], s)) for z in Z for s in ("ALBD", "COMP", "NORM")] + [(AS.ATLAS, n) for n in ("CKP_GRAVURES_ALBD.png", "CKP_GRAVURES_EMIS.png", "CKP_VOYANTS_ALBD.png")]; manque = []
    for s, n in L:
        f = os.path.join(s, n)
        if not os.path.exists(f): manque.append(n); continue
        for b in ([n, "CKP_VOYANTS_EMIS.png"] if n == "CKP_VOYANTS_ALBD.png" else [n]): shutil.copyfile(f, os.path.join(d, b + ".neuf")); os.replace(os.path.join(d, b + ".neuf"), os.path.join(d, b))
    if manque: print("  cartes absentes :", manque)
    return manque


def mouvements(Z):
    M = []
    for z in Z:
        f = os.path.join(D, "zones", z, "sortie", "mouvements.json")
        if os.path.exists(f):
            for m in json.load(open(f, encoding="utf-8")): m["zone"] = z; M.append(m)
    return M


def tout(Z, niveaux=(0, 1, 2, 3, 4)):
    t0 = time.time(); os.makedirs(os.path.join(JEU, "model"), exist_ok=True); manque = cartes(Z); M = mouvements(Z); X = noeuds(Z, M); P, table = pistes(M, X); lo, hi = boite(X); F = lambda q: os.path.join(JEU, "model", "%s_LOD%d.gltf" % (NOM, q)); C = []; r = {}; pc = collision_planche(X); C = ([pc] if pc else []) + volumes()
    if 0 in niveaux: r[0] = ecrit(X, F(0), P, C)
    Y = X
    for q in (1, 2, 3):
        if q in niveaux: Y = niveau(X, q, M); r[q] = ecrit(Y, F(q), P)
    if 4 in niveaux: r[4] = ecrit(plein(dernier(Y), lo, hi), F(4))
    ecrit_json(os.path.join(JEU, "animations.json"), table); ecrit_json(os.path.join(JEU, "noeuds.json"), {n: dict(parent=a.parent, triangles=a.tris(), taille_mm=round(a.taille(), 1), matieres=sorted(a.prims), objets=a.objets) for n, a in X.items()})
    x = "<?xml version=\\"1.0\\" encoding=\\"utf-8\\"?>\\n<ModelInfo version=\\"1.1\\">\\n\\t<LODS>\\n" + "".join("\\t\\t<LOD minSize=\\"%g\\" ModelFile=\\"%s_LOD%d.gltf\\"/>\\n" % (SEUILS[q], NOM, q) for q in range(5)) + "\\t</LODS>\\n</ModelInfo>\\n"; open(os.path.join(JEU, NOM + "_NIVEAUX.xml"), "w", encoding="utf-8", newline="\\n").write(x); print("export ecrit dans %s en %.0f s ; cartes absentes : %s" % (JEU, time.time() - t0, manque or "aucune")); return r, manque


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; opt = dict(x.split("=", 1) for x in a if "=" in x); vide(); Z, defauts = AS.reunit(opt["zones"].split(",") if "zones" in opt else None); AS.textes(Z)
    for d in defauts: print("DEFAUT", d)
    tout(Z, tuple(int(q) for q in opt.get("niveaux", "0,1,2,3,4").split(",")))
'''
open(p, "w", encoding="utf-8", newline="\n").write(s); import ast; ast.parse(s); print("jeu.py ok")

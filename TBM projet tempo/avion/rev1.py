# corrections de la relecture finale, 1 : peinture du fuselage (bords nets, joints, rivets, ventre, etiquettes de la livree blanche)
import sys
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/fuselage/"
def patch(f, R):
    b = open(S + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, c)
    open(S + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
patch("decoration.py", [
    ('def couches(X, pas=.05):\n    """[(nom de peinture, couverture 0..1)] de bas en haut. X : (n, 3), pas : largeur d\'un pixel (scalaire ou (n,)), pour des bords nets sans crenelage."""\n',
     'def couches(X, pas=.05, derive=True):\n    """[(nom de peinture, couverture 0..1)] de bas en haut. X : (n, 3), pas : largeur d\'un pixel (scalaire ou (n,)), pour des bords nets sans crenelage.\n    derive=False : ces points sont sur la peau du fuselage, meme au ras de l\'arete dorsale (la hauteur seule ne suffit pas a les separer)."""\n'),
    ("der = (a < -250) & (y > pied - .05) & (np.abs(x) < 6) ", "der = (a < -250) & (y > pied - .05) & (np.abs(x) < 6) & bool(derive) "),
    ("esse = np.where(~av, et(-ea, er), -9) ", "esse = np.where(~av, et(FILET / 2 - ea, er + FILET / 2), -9) "),
    ('def couleur(X, pas=.05):\n', 'def couleur(X, pas=.05, derive=True):\n'),
    ("    for nom, w in couches(X, pas):\n", "    for nom, w in couches(X, pas, derive):\n")])
patch("peindre_fus.py", [
    ("def bosse(nor, h, px):\n", '''def pas_reel(P, m, px):
    """taille dans l'espace, en pouces, de chaque pixel de m : le plus grand des deux pas de la feuille. Un depliage etire ou penche elargit les pixels : un filet garde alors un bord doux au lieu de marches."""
    I, J = np.nonzero(m); n = m.shape[0] - 1; Q = P[I, J]; g = np.zeros(len(I), np.float32)
    for di, dj in ((0, 1), (1, 0)):
        d = np.minimum(*(np.linalg.norm(P[np.clip(I + s * di, 0, n), np.clip(J + s * dj, 0, n)] - Q, axis=1) for s in (1, -1))); g = np.maximum(g, np.where(d < 4 * px, d, px))      # le plus petit des deux voisins : l'autre peut etre hors de l'ilot
    return np.clip(1.15 * g, .7 * px, 4 * px).astype(np.float32)


def bosse(nor, h, px):
'''),
    ("print(\"   %.1f px/in, %.1f millions de pixels peints\" % (1 / px, len(X) / 1e6)); dj, dr = TR.lit(X); dj[vis] = dr[vis] = 9\n",
     "pr = pas_reel(F0.P, pe, px); print(\"   %.1f px/in, %.1f millions de pixels peints ; pas reel : mediane %.3f, 95 %% %.3f po\" % (1 / px, len(X) / 1e6, np.median(pr), np.percentile(pr, 95))); dj, dr = TR.lit(X); dj[vis] = dr[vis] = 9\n"),
    ("            h = np.zeros(num.shape, np.float32); h[pe] = -.0060 * np.exp(-(dj / .045) ** 2) - .0030 * np.exp(-(dr / .070) ** 2); bosse(nor, h, px); del h\n"
     "            trace = .34 * np.clip(.5 + (.030 - dj) / px, 0, 1) + .085 * np.exp(-((dr - .082) / .030) ** 2)      # joint : trait sombre ; rivet : cerne a peine marque\n",
     "            fin = px < .07; w = np.full(len(X), .045, np.float32) if fin else np.maximum(.045, 2.4 * pr)      # peau arriere : ses pixels sont trop gros pour une rainure de 2 mm, elle est alors plus large et plus douce\n"
     "            h = np.zeros(num.shape, np.float32); h[pe] = -.0060 * np.sqrt(.045 / w) * np.exp(-(dj / w) ** 2) - (.0030 * np.exp(-(dr / .070) ** 2) if fin else 0); bosse(nor, h, px); del h\n"
     "            trace = .34 * np.clip(np.minimum(dj + pr / 2, .030) - np.maximum(dj - pr / 2, -.030), 0, None) / pr + (.085 * np.exp(-((dr - .082) / .030) ** 2) if fin else .045 * np.exp(-(dr / .13) ** 2))      # joint : trait sombre de .060 po, part exacte du pixel couverte ; rivet : cerne a peine marque, ou point doux si les pixels sont gros\n"),
    ("zip(*[DC.couleur(X[i:i + 2000000], px) for i in range(0, len(X), 2000000)])", "zip(*[DC.couleur(X[i:i + 2000000], pr[i:i + 2000000], L != \"B\") for i in range(0, len(X), 2000000)])")])
patch("patine_fus.py", [("br(F, p, (.55, .55, 20.0), 4, 83)", "br(F, p, (.55, 8.0, 20.0), 4, 83)")])
patch("etiquettes_fus.py", [
    ('XML = "<Bitmap', 'NOIRCIR = ("keep_clean_g", "keep_clean_d", "numero_g", "numero_d", "pc_fermer_dehors")      # textes blancs poses a meme la peinture : noirs dans la livree blanche\nXML = "<Bitmap'),
    ('    f = os.path.join(SORTIE, "TBM960_ETIQUETTES_ALBD.png"); Image.fromarray(a).save(f, compress_level=6); open(f + ".xml", "w", encoding="utf-8", newline="\\n").write(XML); json.dump(',
     '''    def range_image(a, dossier):
        os.makedirs(dossier, exist_ok=True); f = os.path.join(dossier, "TBM960_ETIQUETTES_ALBD.png"); Image.fromarray(a).save(f, compress_level=6); open(f + ".xml", "w", encoding="utf-8", newline="\\n").write(XML)
    range_image(a, SORTIE); b = a.copy()
    for n in NOIRCIR: x, y, w, h = R[n]; b[y - 3:y + h + 3, x - 3:x + w + 3, :3] = (20, 20, 22)
    range_image(b, os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + ".BLANC_NEUTRE")); json.dump('''),
    ("T, SORTIE = sys.argv[1], sys.argv[2]; ", "T, SORTIE = sys.argv[1], sys.argv[2]\n")])

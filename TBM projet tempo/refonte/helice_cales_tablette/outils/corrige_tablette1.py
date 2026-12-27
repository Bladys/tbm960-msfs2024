# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/tablette/src/"
remplace(S + "coque.py", [("def pastille(cote, c, l, h, s, m, n=3):", "def pastille(cote, c, l, h, s, m, n=4):")])
t = open(S + "pieces_tab.py", encoding="utf-8").read().replace("\r\n", "\n")
a = t.index("PAL = {m: ("); b = t.index("#            place dans la texture"); c = t.index("TEXTE = {"); d = t.index("def plan_texte(k):"); e = t.index("def textures(dossier=None):"); f = t.index("DIRU, DIRV = "); g = t.index("def quad_texte(k"); h = t.index("def tolerance(k, g, q):"); i = t.index("def pieces(q, tol=tolerance):"); z = t.index('if __name__ == "__main__":')
remplace(S + "pieces_tab.py", [
('"""Pieces allegees de la tablette et du support, dans le repere du fichier de l\'utilisateur : pieces(q) -> liste de (nom, groupe, sommets, faces, matieres, normales par coin). Texture unique : palette de couleurs et inscriptions."""',
 '"""Pieces allegees de la tablette et du support, dans le repere du fichier de l\'utilisateur : pieces(q) -> liste de (nom, groupe, sommets, faces, matieres, normales par coin).\nLe niveau 0 a un vrai depliage et une planche peinte (cuit_tablette.py, peint_tablette.py) : les petites pieces (vis, grilles, prise, reperes, inscriptions) y sont fondues dans le relief. Les niveaux 1 a 3, vus a plus de deux metres, prennent leur couleur dans une rangee de cases en haut de la meme planche."""'),
("from PIL import Image, ImageDraw\nimport leger as L, pose as P\n", "import leger as L, pose as P\n"),
(t[a:b], '''PAL = {m: (tuple(B["matieres"][m]["couleur"][:3]), B["matieres"][m]["metal"], B["matieres"][m]["rugosite"]) for m in MATS}; PAL["Display | Black glass (off)"] = ((.0006, .0006, .0007), 0, .206); PAL.update(EXTRA)
# metal et rugosite reels de chaque matiere (le fichier d'origine melangeait metal et peinture, ce que le jeu rend gris) ; les teintes restent celles de l'utilisateur
REEL = {"Aluminum • controls": (1, .30), "Aluminum • graphite": (1, .32), "Back • brushed aluminum": (1, .36), "Bevel • titanium": (1, .22), "Glass • black bezel": (0, .10), "Lens • highlight": (0, .10), "Lens • sapphire": (0, .06), "Mount | Graphite polymer": (0, .48), "Mount | Gunmetal": (1, .34), "Mount | Jet black": (0, .38), "Mount | Machined hardware": (1, .27), "Mount | Marking": (0, .45),
        "Mount | Recess": (0, .62), "Mount | Red anodized": (1, .30), "Mount | Silicone": (0, .72), "Obsidian • seals": (0, .60), "Trim • anodized red": (1, .27), "GLISSIERE": (1, .34)}
PAL = {m: (c, *REEL.get(m, (me, ru))) for m, (c, me, ru) in PAL.items()}; CASE = {m: i for i, m in enumerate(PAL)}
TX = TY = 2048; CP = 24; RANG = 28                                                # planche ; cote d'une case ; hauteur reservee en haut de la planche
'''),
(t[b:d], '''# petites pieces fondues dans le relief et la couleur de la planche : elles depassent de moins de 1,5 mm de la piece qui les porte
RELIEF = ("Speaker", "Lower grille", "Camera", "USB-C", "mark 1", "mark 2", "|  plus", "|  recess", "Allen recess", "Grip | heel screw", "stud |", "catch |", "fixing |", "spindle | washer", "nut | washer", "| vent", "M_Slide | index", "thumb ridge", "Grip | inset", "| signal", "Front | accent", "Release | grip", "guide slot", "lower relief", "accent line", "M_Arm | channel", "back rail", "recessed web", "red dash", "bevel groove", "Axle_rim", "_Key_", "_Hex_", "_Inset_", "_Bolt_", "_Rivet_", "Tab_grip", "Thumb_rib", "Lock_indicator")
en_relief = lambda k: any(w in k for w in RELIEF) or k in L.TEXTES
COQUE = ("Frame  •  260 × 180", "Back  •  satin panel", "Glass bezel", "Power  |  button", "Volume  |  +", "Volume  |  −")      # refaites par coque.py


'''),
(t[d:f], ''''''),
(t[g:h], ''''''),
('''    k = P.sommets(k); ''' if False else '''    V = P.sommets(k); t = np.sort(V.max(0) - V.min(0)) * 1000
    if q == 0:
        if g == "T": return 1.0e-4 if "Frame" in k else 2e-4 if "Power" in k or "Volume" in k else 3e-4
''', '''    if k in COQUE or (q == 0 and en_relief(k)): return None
    V = P.sommets(k); t = np.sort(V.max(0) - V.min(0)) * 1000
    if q == 0:
'''),
(t[z:], '''if __name__ == "__main__":
    from collections import Counter
    c = Counter(); R = pieces(0)
    for k, g, X, F, M, N in R: c[g] += sum(len(f) - 2 for f in F)
    print("palette", len(PAL), "teintes ; LOD0 avant retrait des faces cachees, sans la coque :", sum(c.values()), dict(c)); big = sorted(((sum(len(f) - 2 for f in F), k) for k, g, X, F, M, N in R), reverse=True)[:30]; print(big); print("fondues dans le relief :", sum(en_relief(k) for k in O), "pieces")
'''),
])

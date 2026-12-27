"""Adapte les autres fichiers source au nouveau cote gauche : piece gaufree a motif repete, vanne de cloison, tirants, etiquettes."""
import os, ast
S = "src/"
def edite(p, L):
    t = open(S + p, encoding="utf-8").read()
    for a, b in L:
        assert t.count(a) == 1, (p, t.count(a), a[:90]); t = t.replace(a, b)
    ast.parse(t); open(S + p, "w", encoding="utf-8", newline="\n").write(t)
edite("finitions.py", [
 ('    "grille": ((.45, .45, .44), .30, 1, 0, 0, ((.6, .6, .6), 0), 0, "tamis inox"),\n', '    "grille": ((.45, .45, .44), .30, 1, 0, 0, ((.6, .6, .6), 0), 0, "tamis inox"),\n    "gaufre": ((.560, .550, .530), .24, 1, 0, 0, ((.7, .7, .7), 0), 0, "feuille d\'inox gaufrée"),\n    "beige_brosse": ((.430, .375, .280), .40, .45, .10, .10, ((.66, .62, .54), .45), .22, "boîtier brossé"),\n'),
])
edite("cuire_moteur.py", [
 ('"manchon_rouge": ("tresse", .16, .0050)', '"beige_brosse": ("brosse", .10, .0016), "manchon_rouge": ("tresse", .16, .0050)'),
 ('or o["atlas"] == "G"', 'or o["atlas"] == "G"'),
])
edite("construire_moteur.py", [
 ('pose(P.caisson(), "CAISSON_ISOLE", A, "Caisson isolé par un treillis inox", "[V]", (30, -10, -60), **k)\n',
  'a, b = P.caisson(); pose(a, "CAISSON_ISOLE", A, "Caisson habillé d\'une feuille d\'inox gaufrée", "[V]", (30, -10, -60), atlas="W"); pose(b, "CAISSON_FERRURES", A, "Ourlets, prises et ferrures du caisson", "[V]", (30, -10, -60), **k)\n'),
 ('pose(P.boitiers_divers(), "BOITIERS_DIVERS", A, "Boîtier électronique, miroir de lecture d\'huile, fusible", "[V]", (4, 16, -70), **k)\n',
  'pose(P.boitiers_divers(), "BOITIERS_DIVERS", A, "Boîtier électronique, miroir de lecture d\'huile", "[V]", (4, 16, -70), **k)\npose(P.vanne_cloison(), "VANNE_CLOISON", A, "Vanne noire de la cloison, sa ferrure ; soufflet derrière l\'alternateur", "[V] fonction du soufflet non identifiée", (16, 4, -86), **k)\n'),
 ('RADIATEUR_HUILE=.8, CAISSON_ISOLE=.85,', 'RADIATEUR_HUILE=.8,'),
 ('# texture de 16 x 16 mailles\n', '# texture de 16 x 16 mailles\n    g = bpy.data.objects["CAISSON_ISOLE"].data; AT.ecrit_uv(g, AT.coins(g)["uv"] * [1 / 2.0, 1 / 2.08])                                                                    # motif de 16 x 16 bossages, quinconce\n'),
])
edite("msfs.py", [
 ('I="TBM960_CAPOT_INT", G="TBM960_TAMIS").items()}', 'I="TBM960_CAPOT_INT", G="TBM960_TAMIS", W="TBM960_GAUFRE").items()}'),
])
edite("peindre_moteur.py", [
 ("[lettres MNIKG] ", "[lettres MNIKGW]"), ('else "MNIKG"', 'else "MNIKGW"'),
 ('tamis() if L == "G" else ', 'tamis() if L == "G" else gaufre() if L == "W" else '),
 ('\n\nif __name__ == "__main__":', '''

def gaufre(n=512, rangs=16):
    """Feuille d'inox gaufree du caisson : bossages ronds en quinconce, un tous les .125 x .130 in, image repetable (2,0 x 2,08 in)."""
    p = n / rangs; X, Y = np.meshgrid(np.arange(n) + .5, np.arange(n) + .5); H = np.zeros((n, n))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            j = np.floor(Y / p) + dy; i = np.floor(X / p - .5 * (j % 2)) + dx; r = np.hypot(X - (i + .5 + .5 * (j % 2)) * p, Y - (j + .5) * p) / p; H = np.maximum(H, np.clip(1 - (r / .47) ** 2, 0, 1) ** .8)
    f = lambda k, g: sum(np.sin(2 * np.pi * (a * X + b * Y) / n + c) * d for a, b, c, d in zip(*np.random.RandomState(g).randint(-k, k + 1, (2, 14)), np.random.RandomState(g + 1).uniform(0, 6.28, 14), np.random.RandomState(g + 2).uniform(.3, 1, 14))) / 5
    plis = f(3, 7); h = H * p * .26 + plis * p * .55; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; N = np.stack([-gx, gy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    t = 1 + .05 * f(5, 21) + .05 * (H - .5); a = srgb(np.clip(np.stack([.560 * t, .550 * t, .530 * t], -1), 0, 1).astype(np.float32)); ao = np.clip(.80 + .20 * H, 0, 1)
    ecris(a, "TBM960_GAUFRE", "ALBD", SORTIE); ecris(np.dstack([ao, np.clip(.25 + .05 * f(6, 33) - .03 * H, .12, .5), np.ones((n, n))]), "TBM960_GAUFRE", "COMP", SORTIE); ecris(N * .5 + .5, "TBM960_GAUFRE", "NORM", SORTIE)


if __name__ == "__main__":'''),
])
edite("exporter_moteur.py", [
 ("POUTRE_CENTRALE FERRURES_VERTES CAISSON_ISOLE\"", "POUTRE_CENTRALE FERRURES_VERTES CAISSON_ISOLE CAISSON_FERRURES\""),
 ("COURROIES BOITIERS_DIVERS RADIATEUR_HUILE", "COURROIES BOITIERS_DIVERS VANNE_CLOISON RADIATEUR_HUILE"),
 ('    if l == "G":  ', '    if l in "GW":'),
 ('if l != "G" and len(x.data.polygons):', 'if l not in "GW" and len(x.data.polygons):'),
])
edite("decors.py", [
 ('o=s_(11.85 + 2.2 * .940, 2.75 - 2.2 * .342, 56.80), n=(.940, -.342, 0), x=(-.342, -.940, 0), l=1.75, h=1.45', 'o=s_(13.35 + 2.66 * .966, 5.0 + 2.66 * .259, 55.02), n=(.966, .259, 0), x=(.259, -.966, 0), l=1.55, h=.74'),
 ('o=s_(7.0 + 2.3 * .537, 10.3 + 2.3 * .843, 58.2)', 'o=s_(7.2 + 2.3 * .537, 10.15 + 2.3 * .843, 57.4)'),
])
print("ok")

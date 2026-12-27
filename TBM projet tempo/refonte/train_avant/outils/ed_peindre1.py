# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, __file__.replace("\\", "/").rsplit("ed_", 1)[0])
from edite import edite
edite("peindre_train.py", [
    ("La bande du haut de TBM960_ROUE est reservee a la roue floue : exporter_train.py y ecrit la moyenne des couleurs sur un tour.\"\"\"\n",
     "La bande du haut de TBM960_ROUE est reservee a la roue floue : exporter_train.py y ecrit la moyenne des couleurs sur un tour.\n"
     "Tailles : couleur a la taille cuite (4096) ; COMP a la moitie, et le relief des logements et trappes aussi. La COMP de la roue reste entiere ici : exporter_train.py la reduit apres y avoir ecrit la roue floue.\"\"\"\n"),
    ("def numeros(nom):\n",
     "def demi(sortie, sorte, dossier):\n"
     "    \"\"\"Ramene une carte deja ecrite a la moitie de sa taille : moyenne de quatre pixels ; les vecteurs du relief retrouvent la norme 1.\"\"\"\n"
     "    f = os.path.join(dossier, \"%s_%s.png\" % (sortie, sorte)); a = np.asarray(Image.open(f).convert(\"RGB\"), np.float32) / 255; h, l = a.shape[:2]; a = a.reshape(h // 2, 2, l // 2, 2, 3).mean((1, 3))\n"
     "    if sorte == \"NORM\": v = a * 2 - 1; a = v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6) * .5 + .5\n"
     "    Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype(np.uint8)).save(f, optimize=False, compress_level=6)\n"
     "\n\n"
     "def numeros(nom):\n"),
    ("ecris(nor, sortie, \"NORM\", SORTIE, fond if L == \"S\" else None)\n",
     "ecris(nor, sortie, \"NORM\", SORTIE, fond if L == \"S\" else None)\n    for s in {\"T\": (\"COMP\",), \"S\": (\"COMP\", \"NORM\"), \"R\": ()}[L]: demi(sortie, s, SORTIE)\n"),
    ("ecris(comp(ao, orm), sortie, \"COMP\", dossier, fond)\nprint(\"peinture terminee\")", "ecris(comp(ao, orm), sortie, \"COMP\", dossier, fond); demi(sortie, \"COMP\", dossier)\nprint(\"peinture terminee\")"),
])
edite("exporter_train.py", [
    ("dict(T=4096, S=4096, R=2048), CACHE", "dict(T=4096, S=4096, R=4096), CACHE"),
    ("MR = next((o.data.materials[0] for o in E.SRC.values() if o[\"atlas\"] == \"R\"), None); FLOU = ",
     "\n\ndef comp_roue(moitie):\n"
     "    \"\"\"La roue floue s'ecrit dans la couleur et la COMP a la meme taille ; la COMP est rendue a la moitie ensuite. Relancer l'export ne change rien de plus.\"\"\"\n"
     "    t = lambda s: os.path.join(PROJET, \"texture\", \"TBM960_ROUE_%s.png\" % s)\n"
     "    if not os.path.exists(t(\"COMP\")): return\n"
     "    a, b = (bpy.data.images.load(t(s), check_existing=False) for s in (\"ALBD\", \"COMP\")); b.colorspace_settings.name = \"Non-Color\"; n, m = a.size[0], b.size[0]; v = n // 2 if moitie else n; bpy.data.images.remove(a)\n"
     "    if m != v:\n"
     "        p = np.zeros(m * m * b.channels, np.float32); b.pixels.foreach_get(p); p = p.reshape(m, m, -1); p = p.reshape(v, m // v, v, m // v, -1).mean((1, 3)) if m > v else p.repeat(v // m, 0).repeat(v // m, 1)\n"
     "        b.scale(v, v); b.pixels.foreach_set(p.astype(np.float32).ravel()); b.filepath_raw = t(\"COMP\"); b.file_format = \"PNG\"; b.save(); print(\"COMP de la roue : %d -> %d\" % (m, v))\n"
     "    bpy.data.images.remove(b)\n"
     "\n\n"
     "if G[\"ROUE\"]: comp_roue(False)\n"
     "MR = next((o.data.materials[0] for o in E.SRC.values() if o[\"atlas\"] == \"R\"), None); FLOU = "),
    ("FLOU_ME = FLOU.data.copy() if FLOU else None\n", "FLOU_ME = FLOU.data.copy() if FLOU else None\nif G[\"ROUE\"]: comp_roue(True)\n"),
])

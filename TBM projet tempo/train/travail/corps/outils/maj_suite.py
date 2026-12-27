# -*- coding: utf-8 -*-
"""Remplace la fin du fichier du module (percages, fut, pieces) par la version complete de suite.txt."""
import io, os
ICI = os.path.dirname(os.path.abspath(__file__)); F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()
i = s.index("    if not perce:\n"); j = s.rfind("    # sieges plats", 0, i); i = j if j > 0 else i
tete = s[:i]
if "import atlas as AT" not in tete:
    tete = tete.replace("import cotes_train as K\n", "import cotes_train as K\nimport atlas as AT\nimport bpy\n", 1)
suite = io.open(os.path.join(ICI, "suite.txt"), encoding="utf-8").read()
io.open(F, "w", encoding="utf-8", newline="\n").write(tete + suite); print("ecrit", len(tete), len(suite))

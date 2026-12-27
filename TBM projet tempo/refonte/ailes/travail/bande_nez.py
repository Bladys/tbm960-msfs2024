# ecart entre la bande de caoutchouc du nez de volet (cordes entre nt sections) et la surface exacte du volet
import sys, os; sys.dont_write_bytecode = True
os.environ["FAMILLE"] = "aile"; sys.path.insert(0, "refonte/atelier/commun")
import chemin, numpy as np
src = open("refonte/atelier/aile/pieces_aile_volet.py", encoding="utf-8").read()
import re
print([l for l in src.split("\n")[:60] if "import" in l][:12])
i = src.index("import"); j = src.index("# ================================================================== liste")

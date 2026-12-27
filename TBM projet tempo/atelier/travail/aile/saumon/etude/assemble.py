# assemble le module a partir de ses parties : partie1_surface.py, partie2.py, partie3.py, partie4.py
import sys, os
fd, et = sys.argv[1], sys.argv[2]; f = fd + "/pieces_aile_saumon.py"; s = open(et + "/partie1_surface.py", encoding="utf-8").read(); s = s[:s.index("# ==== FIN DE LA SURFACE")]; s = "\n".join(l for l in s.split("\n") if not l.startswith(("from geo import", "from formes import")))
p = "".join("\n\n" + open(et + "/" + n, encoding="utf-8").read().strip("\n") for n in ("partie2.py", "partie3.py", "partie4.py") if os.path.exists(et + "/" + n))
imp = []; reste = []
for l in p.split("\n"): (imp if l.startswith(("import ", "from ")) else reste).append(l)
s = s.replace("import numpy as np\n", "import numpy as np\n", 1); i = s.index("MM = 1 / 25.4"); t = s[:i].rstrip("\n") + "\n" + "\n".join(x for x in dict.fromkeys(imp) if x not in s[:i]) + "\n\n" + s[i:].rstrip("\n") + "\n# ==== FIN DE LA SURFACE\n" + "\n".join(reste).strip("\n") + "\n"
compile(t, f, "exec"); open(f, "w", encoding="utf-8").write(t); print("assemble", len(t), "caracteres")

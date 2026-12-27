# remplace ou s'arrete : edite.py fichier_source fichier_de_paires.py ; les paires sont une liste R = [(ancien, nouveau), ...]
import sys, os, runpy, time
f, r = sys.argv[1:3]; s = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in s; t = s.replace("\r\n", "\n"); R = runpy.run_path(r)["R"]
for i, (a, b) in enumerate(R):
    n = t.count(a)
    if n != 1: sys.exit("paire %d : ancien texte trouve %d fois, rien n'est ecrit\n%s" % (i, n, a[:160]))
    t = t.replace(a, b)
compile(t, f, "exec"); q = f + ".train_tmp"; open(q, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); os.replace(q, f); print("ecrit", f, len(R), "remplacements", time.strftime("%H:%M:%S"))

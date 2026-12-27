# Assemble les chapitres travail/md/NN_*.md en faits_cabine.md (UTF-8, fins de ligne LF)
import glob, os
R = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/"
f = sorted(glob.glob(R + "travail/md/[0-9][0-9]_*.md"))
t = "\n\n".join(open(p, encoding="utf-8").read().strip() for p in f) + "\n"
open(R + "faits_cabine.md", "w", encoding="utf-8", newline="\n").write(t)
print(len(f), "chapitres,", len(t.split()), "mots,", t.count("\n"), "lignes")

import os, re
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + "/"; f = R + "outils/assemblage.sh"; t = open(f, encoding="utf-8").read()
def ch(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
i = t.index("CHAINES=("); j = t.index("# definition <numero>")
t = t[:i] + '''CH5="5.1 5.2 5.3"; CH6="6.1 6.2 6.3 6.4 6.5 6.6 6.7 6.8"
perime() { local s x; case $1 in 1.*) s="1.1 1.2 1.3 1.4 1.5 1.6 1.7 1.8 1.9";; 2.[12]) s="2.1 2.2";; 2.[3-7]) s="2.3 2.4 2.5 2.6 2.7";; 2.*) s="2.8 2.9";; 3.[1-4]) s="3.1 3.2 3.3 3.4";; 3.[67]) s="3.6 3.7";; 5.*) s="$CH5 $CH6";; 6.*) s="$CH6";; *) s="$1";; esac
  s=" $s "; s="${s#* $1 }"; case $1 in 1.9|2.2|2.7|2.9|3.3|3.4|3.7|4.1) s="$s $CH5 $CH6";; esac
  for x in $s; do ! fait "$x" || echo "perimee : $1 a ete refaite" > "$FAITS/$x"; done; return 0; }
''' + t[j:]
i = t.index("e5_3() {"); j = t.index("\n", i)
t = t[:i] + '''e5_3() { local c; py "$R/outils/poids_textures.py" "$PROJ" livree=RAYSTUDIO_N530VX limite=1100 > "$G/5.3_poids.txt" 2>&1; c=$?; cat "$G/5.3_poids.txt"; awk '/ images, .* Mo/ && $5 + 0 > 1065 && $5 + 0 <= 1100 {print "A VOIR " $5 " Mo : sous le plafond de 1100, au-dessus de la visee de 1065"}' "$G/5.3_poids.txt"; return $c; }''' + t[j:]
i = t.index("etiquettes_at() {"); j = t.index("\n", i)
t = t[:i] + '''etiquettes_at() { local c; py "$CO/dessiner.py" || return 1; py "$CO/etiquettes.py" "$1" "$1/projet/texture" > "$1/etiquettes.log" 2>&1; c=$?; cat "$1/etiquettes.log"; ! grep -q "images absentes" "$1/etiquettes.log" || { echo "ECHEC  etiquettes sans dessin"; c=1; }; return $c; }''' + t[j:]
open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f)

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from remplace import change
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + "/"
t = open(R + "outils/assemblage.sh", encoding="utf-8").read(); i, k = t.index('e5_1() {'), t.index('e5_2() {')
change(R + "outils/assemblage.sh", [
 (t[i:k], '''e5_1() { py - "$PROJ" "$COTE" <<'PY'
import filecmp, os, sys
P, C = sys.argv[1:]; mal = n = 0; T = os.path.join(C, "texture")      # chaque planche neutre remplacee pendant l'assemblage doit l'avoir ete aussi dans les livrees qui la repeignent
for f in sorted(os.listdir(T)) if os.path.isdir(T) else []:
    if not f.endswith(".png") or filecmp.cmp(os.path.join(T, f), os.path.join(P, "texture", f), shallow=False): continue
    n += 1
    for d in ("texture.BLANC_NEUTRE", "texture.CONE_NOIR", "texture.NOIR_INTEGRAL"):
        if os.path.exists(os.path.join(P, d, f)) and not os.path.exists(os.path.join(C, d, f)): print("ECHEC ", d, f, ": la planche neutre a change, pas celle-ci"); mal += 1
print("LIVREES de base :", "a jour, %d planche(s) neutre(s) remplacee(s)" % n if not mal else "%d image(s) a repeindre" % mal); sys.exit(bool(mal))
PY
}
'''),
 ('''py "$SF/verifier_export_fus.py" "$PROJ/model" || n=1; [ $n = 0 ] && echo "CONTROLES finis"; }''', '''[ $n = 0 ] && echo "CONTROLES finis"; }      # verifier_export_fus.py ne vaut que juste apres l'export (1.7) : plein_format.py change ensuite l'ecriture des cables, et sa mesure devient fausse'''),
 ('6.7|textures, cameras, export|', '6.7|textures et cameras|')])

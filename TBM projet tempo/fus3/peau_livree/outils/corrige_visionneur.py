"""Corrige les textes du visionneur (mouvement 12) dans n'importe quelle version de visionneur_modele.html : corrige_visionneur.py <entree> <sortie>"""
import sys
R=[("<title>TBM 960 : hélice, moteur, capot et train avant</title>","<title>TBM 960 : hélice, moteur, capot, train avant et fuselage</title>"),
 ("content=\"Visionneur 3D du nez du TBM 960 : hélice Hartzell à cinq pales et son mécanisme, moteur PT6E-66XT et ses accessoires, capot, prise d'air et échappements, train avant et son mécanisme.\"",
  "content=\"Visionneur 3D du TBM 960 : hélice Hartzell à cinq pales et son mécanisme, moteur PT6E-66XT et ses accessoires, capot, prise d'air et échappements, train avant et son mécanisme, fuselage avec ses portes, sa cabine et son empennage.\""),
 ("aria-label=\"Nez de l'avion en trois dimensions.","aria-label=\"Avion en trois dimensions."),
 ("<h1 id=\"titre\">Nez du TBM 960</h1><p id=\"sous-titre\">Hélice, moteur, capot et train avant</p>","<h1 id=\"titre\">TBM 960</h1><p id=\"sous-titre\">Hélice, moteur, capot, train avant et fuselage</p>"),
 ("document.title = \"TBM 960 : hélice, moteur, train avant et fuselage\"","document.title = \"TBM 960 : hélice, moteur, capot, train avant et fuselage\""),
 ("const majOuvre = () => { const c = mobile(), b = $(\"#ouvre\"); b.hidden = !c; if (c) b.textContent = (c === \"bouchon\" ? [\"Retirer le bouchon\", \"Remettre le bouchon\"] : [\"Ouvrir la porte\", \"Fermer la porte\"])[+(but[c] > .5)] };",
  "const NOMS_OUVRE = { porte: \"les portes du capot\", f_cabine: \"la porte de cabine\", f_pilote: \"la porte pilote\", f_soute: \"le coffre avant\", f_gpu: \"la prise de parc\", f_issue: \"l'issue de secours\", f_oxygene: \"la porte à oxygène\" };\nconst majOuvre = () => { const c = mobile(), b = $(\"#ouvre\"); b.hidden = !c; if (c) b.textContent = c === \"bouchon\" ? [\"Retirer le bouchon\", \"Remettre le bouchon\"][+(but[c] > .5)] : [\"Ouvrir \", \"Fermer \"][+(but[c] > .5)] + (NOMS_OUVRE[c] || \"la porte\") };")]
s=open(sys.argv[1],encoding="utf-8",newline="").read()
for i,(a,b) in enumerate(R):
    n=s.count(a); print(i+1,"fois",n); s=s.replace(a,b)
if len(sys.argv)>2: open(sys.argv[2],"w",encoding="utf-8",newline="").write(s)

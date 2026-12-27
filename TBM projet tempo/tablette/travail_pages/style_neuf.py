# CSS et HTML : pages Flight, Performance, Settings, chargement et clavier.
import pathlib, os
D = pathlib.Path(__file__).resolve().parent.parent / "ecran2"
def poser(f, t):
    n = f.with_name(f.name + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(f.name, len(t))
f = D / "TBM960_Tablette.css"; t = f.read_text(encoding="utf-8")
def r(a, b):
    global t; assert t.count(a) == 1, (t.count(a), a[:90]); t = t.replace(a, b)
r('#Tablette .ombre {', '/* texte long, coupe entre les mots */\n#Tablette .libre { white-space: pre-wrap; word-wrap: break-word; line-height: 36px !important; }\n#Tablette .ombre {')
r('#Tablette .point-vide { fill: #0b0f14;', '#Tablette .point-att { fill: #30c6f6; stroke: #ffffff; stroke-width: 3; }\n#Tablette .point-vide { fill: #0b0f14;')
r('#Tablette .verdict[etat="rouge"] { background: #c4120a; color: #ffffff; border-radius: 8px; }', '#Tablette .verdict[etat="rouge"] { background: #c4120a; color: #ffffff; border-radius: 8px; }\n#Tablette .verdict[etat="ambre"] { background: #ff970a; color: #0b0f14; border-radius: 8px; }\n#Tablette .verdict[etat="leg"] { background: #141a22; border-radius: 8px; }')
r('''/* ---- performances, reglages ---- */
#Tablette .refus { white-space: normal; line-height: 40px !important; }
''', '''/* ---- saisie ---- */
#Tablette .champ { background: #10161d; }
#Tablette .afficheur { background: #05080b; border: 2px solid #5d6a78; border-radius: 8px; }

/* ---- legendes : un point de couleur ---- */
#Tablette .pastille { border-radius: 8px; }
#Tablette .p-decollage { background: #1cd858; }
#Tablette .p-atterrissage, #Tablette .p-roulage { background: #30c6f6; }
#Tablette .p-sans { background: #0b0f14; border: 3px solid #ffffff; }
#Tablette .p-air { background: #dfe7ee; }
#Tablette .p-piste { background: #5d6a78; }

/* ---- piste ---- */
#Tablette .piste { fill: #3a4452; }
#Tablette .piste-axe { fill: none; stroke: #dfe7ee; stroke-width: 3; stroke-dasharray: 22 16; }
#Tablette .b-roulage { fill: #30c6f6; }
#Tablette .b-air { fill: #dfe7ee; }
#Tablette .b-hors { fill: #f03325; }

/* ---- reglages ---- */
''')
poser(f, t)
f = D / "TBM960_Tablette.html"; t = f.read_text(encoding="utf-8")
if "dataStorage" not in t:
    t = t.rstrip("\n") + '\n<script type="text/html" import-script="/JS/dataStorage.js"></script>\n'
poser(f, t)

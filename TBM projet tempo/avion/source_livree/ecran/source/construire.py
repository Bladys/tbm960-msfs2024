# Assemble les quatre morceaux du source en TBM960_Ecran.js.
# Le fichier livre est en ASCII pur : les accents des textes deviennent des echappements \uXXXX,
# donc le jeu les affiche juste, quel que soit le codage qu'il suppose.
import sys, pathlib
ICI = pathlib.Path(__file__).resolve().parent
SORTIE = ICI.parent / "sortie/html_ui/Pages/VCockpit/Instruments/Rays/TBM960/Ecran/TBM960_Ecran.js"
texte = "".join((ICI / n).read_text(encoding="utf-8") for n in ("1_base.js", "2_logique.js", "3_vues.js", "4_pages.js"))
hors = sorted({c for c in texte if ord(c) > 255})
if hors:
    sys.exit("caracteres hors latin-1, absents de certaines polices : " + " ".join("U+%04X" % ord(c) for c in hors))
ascii_ = "".join(c if ord(c) < 128 else "\\u%04x" % ord(c) for c in texte)
SORTIE.write_text(ascii_, encoding="ascii", newline="\n")
print(SORTIE.name, len(ascii_), "octets,", ascii_.count("\n"), "lignes,", sum(ord(c) > 127 for c in texte), "accents convertis")
# copie de la page livree pour ouvrir l'essai sans serveur (file://)
import json
page = SORTIE.with_suffix(".html").read_text(encoding="ascii")
(ICI.parent / "essai/page_livree.js").write_text("/* genere par source/construire.py */\nwindow.PAGE_LIVREE = " + json.dumps(page).replace("</", "<\\/") + ";\n", encoding="ascii", newline="\n")
SORTIE.with_suffix(".css").read_text(encoding="ascii")

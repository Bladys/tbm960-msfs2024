import sys
p = sys.argv[1]; s = open(p, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n")
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
if "NOIR_INTEGRAL" in s: print("deja fait"); sys.exit(0)
r("Deux livrées en plus : « Blanc neutre » et « Cône noir ».", "Trois livrées en plus : « Blanc neutre », « Cône noir » et « Noir intégral ».")
r("| Immatriculation | celle choisie dans le simulateur s'écrit sur les deux flancs |", "| Immatriculation | celle choisie dans le simulateur s'écrit sur les deux flancs ; avec « Noir intégral », au pied de la dérive |")
r("remplacer `[TBM960_IMMAT_COULEUR]` par `white` dans `attachments\\Rays\\TBM960_Fuselage\\panel\\panel.cfg`.\n",
  "remplacer `[TBM960_IMMAT_COULEUR]` par `white` dans `attachments\\Rays\\TBM960_Fuselage\\panel\\panel.cfg`.\n"
  "- Livrée « Noir intégral » : l'immatriculation doit être blanche au pied de la dérive, suivre la gouverne quand elle tourne, et ne plus se voir sur les flancs. Sur les autres livrées, rien ne doit être écrit au pied de la dérive. Si ce n'est pas le cas, régler les trois paramètres `TBM960_IMMAT_...` : valeurs générales dans `panel.cfg`, valeurs de la livrée dans `liveries\\Rays\\Noir_Integral\\livery.cfg`.\n"
  "- Les vitres de cabine : bleu sombre sur les livrées normales, claires sur « Noir intégral » (image `TBM960_HUBLOTS_ALBD.png`, dont la transparence règle la teinte).\n")
r("| `texture\\`, `texture.BLANC_NEUTRE\\`, `texture.CONE_NOIR\\` | textures et deux variantes |", "| `texture\\`, `texture.BLANC_NEUTRE\\`, `texture.CONE_NOIR\\`, `texture.NOIR_INTEGRAL\\` | textures et trois variantes |")
r("- Livrée : dessin « Sirocco » du démonstrateur F-HAHF, relevé sur les photos.\n", "- Livrée : dessin « Sirocco » du démonstrateur F-HAHF, relevé sur les photos.\n- Livrée « Noir intégral » : d'après la photo d'un TBM tout noir. Lettres de la dérive d'environ 30 cm de haut, relevées sur cette photo, à 3 cm près.\n")
r("| `TBM960_ETIQUETTES` | {{T_ETIQUETTES}} | placards et marquages |\n", "| `TBM960_ETIQUETTES` | {{T_ETIQUETTES}} | placards et marquages |\n| `TBM960_HUBLOTS` | 64 | teinte unie des vitres de cabine |\n")
r("`texture.CONE_NOIR\\` donne un cône noir satiné à la place du cône poli.\n", "`texture.CONE_NOIR\\` donne un cône noir satiné à la place du cône poli. `texture.NOIR_INTEGRAL\\` peint tout l'avion en noir satiné, avec le cône et les échappements noirs et des vitres claires ; la lèvre d'entrée d'air et les vis restent en métal.\n")
r("L'immatriculation n'est dans aucune texture : le simulateur l'écrit sur deux films transparents, réglés par", "L'immatriculation n'est dans aucune texture : le simulateur l'écrit sur des films transparents, deux sur les flancs et deux au pied de la dérive (coupés en deux par la fente de la gouverne), réglés par")
r("`param.0 = \"TBM960_IMMAT_COULEUR,black\"`. L'image `TBM960_IMMATRICULATION_APERCU_ALBD.png` ne sert", "`param.0 = \"TBM960_IMMAT_COULEUR,black\"`. Celle de la dérive a deux réglages de plus, sa couleur (`TBM960_IMMAT_DERIVE_COULEUR`) et son échelle (`TBM960_IMMAT_DERIVE_ECHELLE` : 1 pour l'afficher, 0.001 pour la cacher). Les images `TBM960_IMMATRICULATION_..._APERCU_ALBD.png` ne servent")
open(p, "w", encoding="utf-8", newline="").write(s.replace("\n", nl)); print("mode d'emploi complete")

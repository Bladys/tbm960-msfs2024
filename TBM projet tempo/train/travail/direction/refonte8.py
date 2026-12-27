"""refonte8 : marche basse, oreille droite a fleur, alesage de l'amortisseur, etrier 17000 un peu plus ouvert, fond de fente des chapes 11002."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r("H_MARCHE = .20                                    # hauteur des rebords a la marche, au-dessus du bout plat [C]\n", "H_MARCHE = .09                                    # hauteur des rebords a la marche, au-dessus du bout plat : 0,09 et 0,20 se superposent aussi bien a la photo, la plus basse laisse passer la chape [E]\n")
# oreille droite
r("# oreilles pendantes : (signe, |X| du trou, Y du trou, debut et fin en Z depuis le bord arriere) ; la gauche est en retrait, la droite deborde en arriere [C]\nOREILLES = [(1, 4.665, 29.15, .26, .55), (-1, 4.635, 29.135, -.13, .16)]",
  "# oreilles pendantes : (signe, |X| du trou, Y du trou, debut et fin en Z depuis le bord arriere) ; la gauche est en retrait [C]. La droite deborde de 0,13 en arriere sur la piece reelle ; elle est mise a fleur, sinon le galet la traverse [E]\nOREILLES = [(1, 4.665, 29.15, .26, .55), (-1, 4.635, 29.135, 0.0, .29)]")
r("    o = moule(moins(moins(f, *poches, r=.02), *trous), (-5.1, 28.8, -2.2)", "    f = moins(f, pave(tra(-4.4, 29.6, z - .5), 1.5, 2.0, 1.0, 0))                             # le conge du pied d'oreille ne deborde pas sur la piste du galet\n    o = moule(moins(moins(f, *poches, r=.02), *trous), (-5.1, 28.8, -2.2)")
# amortisseur : alesage
r('L0, L1, L = _longueurs(); f = L0 - .42; p = _oeil(.210)', 'L0, L1, L = _longueurs(); f = L0 - .42; fond = 2 * L0 - L1 - .84; p = _oeil(.210)')
r('(f - .02, .19), (f + .03, .175), (f + .03, 0)], 17, "anodise_gris", seuil=30, fins=["acier_usine"] * 4 + ["alu_brut"] + ["anodise_gris"] * 3 + ["alu_brut"] * 4 + ["caoutchouc_noir"] * 2)',
  '(f - .02, .19), (f + .03, .175), (f + .03, .124), (fond, .124), (fond, 0)], 16, "gris_boitier", seuil=30, fins=["acier_usine"] * 4 + ["alu_brut"] + ["gris_boitier"] * 3 + ["alu_brut"] * 4 + ["caoutchouc_noir"] * 4)')
r('"""Corps de l\'amortisseur : oeil a rotule sur l\'axe fixe, cylindre anodise, bouts visses, soufflet court [E]."""', '"""Corps de l\'amortisseur : oeil a rotule sur l\'axe fixe, cylindre gris, bouts visses, racleur, alesage ou coulisse la tige [E]."""')
# etrier 17000
r("g, f, e = .285, 1.0, E_U", "g, f, e = .300, 1.02, E_U")
r("[_fente(.265, 1.10, .13, fin).T(M)]", "[_fente(.265, 1.14, .13, fin).T(M)]")
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")

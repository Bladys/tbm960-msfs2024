S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"
t = open(S, encoding="utf-8").read(); a = "def pas_doux(t):"; assert t.count(a) == 1
t = t.replace(a, '''_six_brut = six_pans


def six_pans(*a, **k):
    """geo.six_pans sans les sommets inutilises de la face d'appui."""
    return propre(_six_brut(*a, **k))


def pas_doux(t):''')
open(S, "w", encoding="utf-8", newline="\n").write(t)

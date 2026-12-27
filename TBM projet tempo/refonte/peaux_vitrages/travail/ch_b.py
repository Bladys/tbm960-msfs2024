L = [("                sys.argv = tete + a; sys.path[:]", """                oublie(); sys.argv = tete + a; sys.path[:]"""),
("def passe(W):", '''def oublie():
    """un Blender qui reste ouvert garde en memoire les modules deja lus : sans cet oubli, une piece corrigee entre deux constructions n'est pas prise en compte."""
    for n, m in list(sys.modules.items()):
        f = (getattr(m, "__file__", None) or "").replace(os.sep, "/").lower()
        if "/refonte/" in f and "site-packages" not in f and n not in ("suite", "__main__"): del sys.modules[n]


def passe(W):''')]

L = [("        sys.argv = tete + a; sys.path[:]", """        [sys.modules.pop(n) for n, m in list(sys.modules.items()) if n != "__main__" and "/refonte/" in (getattr(m, "__file__", None) or "").replace(os.sep, "/").lower() and "site-packages" not in m.__file__]      # modules corriges depuis : les relire
        sys.argv = tete + a; sys.path[:]""")]

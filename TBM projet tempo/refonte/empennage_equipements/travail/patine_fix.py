import sys; sys.path.insert(0, sys.argv[1]); from remplace import remplace
for f in sys.argv[2:]:
    remplace(f, [("""    Sources gardees : air tiede et gras sorti des ouies du ventre, air du condenseur, graisse des axes de gouvernes, fond des joints. Boudins : noir uni, polis comme un miroir (N14NX, N961PG, N4MD).\"\"\"
    import patine as PA
""", """    Sources gardees : air tiede et gras sorti des ouies du ventre, fond des joints. Boudins : noir uni, polis comme un miroir (N14NX, N961PG, N4MD).\"\"\"
"""), ("""PA.peau(F, p, .006, .35, 121)          # grain""", """g = br(F, p, .35, 3, 121); F.orm[..., 1] = np.where(p, np.clip(F.orm[..., 1] + .006 * np.clip(g, -1.5, 1.5), .05, .95), F.orm[..., 1])          # grain""")])

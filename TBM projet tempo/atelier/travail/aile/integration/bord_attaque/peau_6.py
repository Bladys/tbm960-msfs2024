rempl('''    def pose(xs, f, face): e = uv(xs, f(xs), face);''', '''    pl = G.PALETTE_D["x"]; ecart = G.PALETTE_D["l"] / 2 + .40; Bd = np.array([pl + ecart * (1 if x > pl else -1) if abs(x - pl) < ecart else x for x in B])      # aile droite : une vis du bord bas ne passe pas sous la platine de la palette de décrochage

    def pose(xs, f, face): e = uv(xs, f(xs), face);''')
rempl('''g(H, 110.2, 230.3), g(B, 110.2, 230.3), "Vis à coupelle des boudins droits")''', '''g(H, 110.2, 230.3), g(Bd, 110.2, 230.3), "Vis à coupelle des boudins droits")''')

f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/dessins_fus_porte_pilote.py"; t = open(f, encoding="utf8").read()
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
r("pp_turn_to_open=(.90, 1.84), pp_grille=(9.36, .44))", "pp_turn_to_open=(.90, 1.84), pp_limites=(9.34, 1.60), pp_hold_pointe=(.50, .27))")
r("Textes et dessins : placards 19, 20, 23 et 24 du manuel PIM TBM 960 (section 2.9), redessines ;", "Textes et dessins : placards 1, 19, 20, 23 et 24 du manuel PIM TBM 960 (section 2.9), redessines et abreges ;")
i = t.index("    # ---- perforations de la grille de desembuage"); j = t.index('if __name__ == "__main__":')
t = t[:i] + '''    # ---- pointe rouge sous l'arc HOLD TO UNLOCK, tournee vers le bouton
    l, h = TAILLES["pp_hold_pointe"]; t = Toile(l, h); t.poly([(-l / 2 + .012, h / 2 - .012), (l / 2 - .012, h / 2 - .012), (0, -h / 2 + .012)], rouge); t.garde("pp_hold_pointe")

    # ---- placard 1 : limites d'emploi (valeurs du manuel, section 2 ; textes abreges), traits et lettres noirs sur la plaque argentee
    l, h = TAILLES["pp_limites"]; t = Toile(l, h); encre = (22, 23, 27, 255); g, gb = police("arial.ttf", .072), police("arialbd.ttf", .078); L_ = lambda P, e: t.d.line([t.p(*v) for v in P], fill=encre, width=round(e * q), joint="curve")

    def cadre(x0, y0, x1, y1, r, e): X0, Y0 = t.p(x0, y1); X1, Y1 = t.p(x1, y0); t.d.rounded_rectangle([X0, Y0, X1, Y1], radius=r * q, outline=encre, width=round(e * q))
    def ecrit(x, y, s, f=g, cale="l"): t.d.text(t.p(x, y), s, font=f, fill=encre, anchor=cale + "m")

    def ligne(x0, x1, y, a, b):
        """intitule a gauche, valeur a droite, tirets entre les deux"""
        ecrit(x0, y, a); ecrit(x1, y, b, cale="r"); u, v = x0 + g.getlength(a) / q + .05, x1 - g.getlength(b) / q - .05
        while u + .05 < v: L_([(u, y - .034), (u + .05, y - .034)], .006); u += .075

    X_, Y_ = l / 2 - .03, h / 2 - .03; cadre(-X_, -Y_, X_, Y_, .20, .008); cadre(-X_ + .05, -Y_ + .05, X_ - .05, Y_ - .05, .16, .016)
    for sg, w, T_ in ((-1, 1.80, ("FLIGHT CONDITIONS :", "DAY AND NIGHT, VFR AND IFR")), (1, 1.80, ("ICING CONDITIONS ALLOWED",))):
        x0 = sg * (X_ - .05); x1 = sg * (X_ - .05 - w); a, b = min(x0, x1), max(x0, x1); cadre(a, Y_ - .37, b, Y_ - .05, .12, .013); [ecrit((a + b) / 2, Y_ - .21 + (.052 if len(T_) == 2 else 0) - .104 * k, s, cale="m") for k, s in enumerate(T_)]
    ecrit(0, Y_ - .15, "NORMAL CATEGORY AIRPLANE", gb, "m"); ecrit(0, Y_ - .275, "COMPLY WITH PLACARDS, MARKINGS AND HANDBOOK", cale="m")
    a, b = -X_ + .14, -1.32; y = Y_ - .47; d = .1125
    for k, (s, v) in enumerate((("INVERTED FLIGHT", "PROHIBITED"), ("ACROBATIC MANEUVERS", "PROHIBITED"), ("INTENTIONAL SPINS", "PROHIBITED"), ("MAX TAKEOFF WEIGHT", "3454 kg / 7615 lb"), ("MAX LANDING WEIGHT", "3225 kg / 7110 lb"), ("LOAD FACTOR, FLAPS UP, BELOW 2984 kg / 6579 lb", "- 1.5 to + 3.8 g"), ("LOAD FACTOR, FLAPS UP, ABOVE 2984 kg / 6579 lb", "- 1.5 to + 3.5 g"), ("LOAD FACTOR, FLAPS DOWN", "0 to + 2 g"))): ligne(a, b, y - k * d, s, v)
    a, b = 1.36, X_ - .14
    for k, (s, v) in enumerate((("MANEUVERING SPEED VA", "158 KIAS"), ("MAX OPERATING SPEED VMO", "266 KIAS"), ("MAX SPEED VFE, FLAPS TAKEOFF", "178 KIAS"), ("MAX SPEED VFE, FLAPS LANDING", "122 KIAS"), ("MAX SPEED GEAR EXTENDED VLE", "178 KIAS"), ("GEAR OPERATING VLO, UP", "150 KIAS"), ("GEAR OPERATING VLO, DOWN", "178 KIAS"))): ligne(a, b, y - (k + .5) * d, s, v)
    for x in (-1.20, 1.24): L_([(x, Y_ - .43), (x, -Y_ + .13)], .009)
    C = [(-.90, -.56), (-.90, -.13), (.62, .16), (.78, .16), (.84, -.56)]; L_(C + C[:2], .016)          # enveloppe masse et centrage
    ecrit(-.05, .115, "MTOW", cale="m"); ecrit(-.03, -.485, "MLW 3225 kg / 7110 lb", cale="m"); ecrit(-1.14, .085, "3354 kg / 7394 lb"); ecrit(-.92, -.022, "23.8 %"); ecrit(1.16, .325, "3454 kg / 7615 lb", cale="r"); ecrit(.56, .225, "34.4 %", cale="r"); ecrit(1.17, .165, "34.7 %", cale="r"); ecrit(-.90, -.64, "23.8 %"); ecrit(.84, -.64, "35.3 %", cale="r")
    t.poly([(-1.17, -.30), (-1.04, -.30), (-1.04, -.265), (-.94, -.34), (-1.04, -.415), (-1.04, -.38), (-1.17, -.38)], encre); t.garde("pp_limites")


''' + t[j:]
compile(t, f, "exec"); open(f, "w", encoding="utf8", newline="\n").write(t); print("ok")

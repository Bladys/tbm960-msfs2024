import io
F='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/moteur/src/decors.py'
s=io.open(F,encoding='utf-8',newline='').read(); nl='\r\n' if '\r\n' in s else '\n'
def r(a,b):
    global s
    a=a.replace('\n',nl); b=b.replace('\n',nl); assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r('''o=e_(8.05, 3.84, 55.45), n=(.9026, .4305, 0), x=(0, 0, -1), l=.62, h=4.30, rug=.14, met=.0)''','''o=e_(7.815, 4.454, 51.89), n=(.866, .5, 0), x=(0, 0, -1), l=.26, h=4.40, rug=.14, met=.0)''')
r('''o=e_(7.30, -4.74, 55.75)''','''o=e_(7.30, -4.74, 51.90)''')
i=s.index('    def ecusson_pwc(d):'); j=s.index('    def champs(d, titre'); 
s=s[:i]+'''    def ecusson_pwc(d):
        """Ecusson rond du motoriste, d'apres la vue officielle de face (f_bas) : disque gris de la fonderie, couronne noire a lettres dorees, ciel bleu, aigle brun de profil, ailes ouvertes qui debordent de la couronne."""
        gris, noir_, ciel, or_ = (108, 107, 105, 255), (40, 36, 31, 255), (51, 154, 220, 255), (196, 162, 104, 255); im = toile(d, gris); dr = ImageDraw.Draw(im); q = PPP * E; c = d["l"] / 2
        for r, k in ((.655, or_), (.640, noir_), (.470, or_), (.456, ciel)):
            dr.ellipse(((c - r) * q, (c - r) * q, (c + r) * q, (c + r) * q), fill=k)
        arc(im, "PRATT & WHITNEY", f("timesbd.ttf", .150), or_, c, c, .553, 90); arc(im, "DEPENDABLE ENGINES", f("timesbd.ttf", .118), or_, c, c, .553, 270, bas=True)
        dr = ImageDraw.Draw(im); P = lambda L: [((c + x) * q, (c - y) * q) for x, y in L]; brun, sombre, bout, bl = (104, 42, 32, 255), (58, 36, 29, 255), (198, 160, 98, 255), (246, 246, 243, 255)
        G = [(-.80, .39), (-.62, .355), (-.34, .355), (-.20, .345), (-.085, .31), (-.02, .25), (.034, .19), (.11, .08), (.20, -.03), (.10, -.12), (-.13, -.10), (-.23, -.03), (-.33, .02), (-.44, .09), (-.55, .125), (-.694, .13), (-.60, .175), (-.77, .20), (-.64, .232), (-.80, .27), (-.66, .288), (-.82, .335), (-.66, .335)]
        D_ = [(.08, .06), (.16, .13), (.24, .165), (.34, .205), (.44, .25), (.53, .285), (.70, .345), (.585, .265), (.715, .275), (.58, .222), (.68, .205), (.555, .160), (.615, .125), (.50, .055), (.39, -.02), (.29, -.09), (.12, -.10)]
        for L in (G, D_):
            dr.polygon(P(L), fill=brun); dr.line(P(L + L[:1]), fill=bout, width=round(.007 * q))
        dr.polygon(P([(-.50, .30), (-.20, .30), (-.05, .22), (.05, .10), (.14, .02), (.10, -.10), (-.10, -.08), (-.22, .02), (-.36, .09)]), fill=sombre); dr.polygon(P([(.17, .09), (.36, .165), (.46, .20), (.42, .08), (.28, -.02), (.16, -.04)]), fill=(128, 44, 38, 255))
        for k in range(9):                                                                               # plumes
            t = k / 8; dr.line(P([(-.16 - .36 * t, .27 + .04 * t), (-.20 - .44 * t, .02 + .13 * t)]), fill=brun if t < .5 else sombre, width=round(.010 * q)); dr.line(P([(.17 + .34 * t, .07 + .15 * t), (.26 + .28 * t, -.06 + .16 * t)]), fill=sombre, width=round(.009 * q))
        dr.polygon(P([(-.13, -.075), (-.27, -.055), (-.42, -.09), (-.466, -.155), (-.43, -.215), (-.30, -.245), (-.15, -.225)]), fill=bl)                        # queue
        dr.polygon(P([(-.17, -.10), (.02, -.09), (.20, -.045), (.30, -.10), (.345, -.18), (.32, -.255), (.18, -.27), (-.04, -.27), (-.18, -.235)]), fill=sombre); dr.polygon(P([(-.18, -.16), (.02, -.18), (.30, -.20), (.31, -.255), (.18, -.268), (-.04, -.268), (-.18, -.235)]), fill=brun)
        dr.polygon(P([(-.24, -.16), (-.15, -.15), (-.14, -.24), (-.21, -.25)]), fill=(206, 140, 74, 255))                                                          # serres
        dr.polygon(P([(.265, -.115), (.32, -.082), (.385, -.092), (.45, -.135), (.47, -.19), (.44, -.235), (.36, -.245), (.30, -.225)]), fill=bl); dr.polygon(P([(.445, -.140), (.50, -.185), (.535, -.275), (.485, -.243), (.43, -.236)]), fill=(240, 186, 84, 255))
        dr.ellipse(((c + .405) * q, (c + .148) * q, (c + .425) * q, (c + .168) * q), fill=(20, 18, 16, 255)); return im

'''.replace('\n',nl)+s[j:]
i=s.index('    def voyant_huile(d):'); j=s.index('    def etiquette_alternateur(d):')
s=s[:i]+'''    def voyant_huile(d):
        """Fente vitree du voyant de niveau d'huile, noire sur la video. Le rouge, le vert et les vis sont en relief (pieces_moteur.voyant)."""
        im = toile(d, (24, 24, 22, 255)); dr = ImageDraw.Draw(im); q = PPP * E; l, h = d["l"], d["h"]
        for x, k in ((.018, 74), (.205, 52)):                                                            # deux aretes de la glace
            dr.rectangle((x * q, .05 * q, (x + .014) * q, (h - .05) * q), fill=(k, k, k - 2, 255))
        return im

'''.replace('\n',nl)+s[j:]
io.open(F,'w',encoding='utf-8',newline='').write(s); print('ok')

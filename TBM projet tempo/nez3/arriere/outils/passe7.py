Z='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/'
def ouvre(n): return open(Z+n,encoding='utf-8',newline='').read()
def garde(n,t): open(Z+n,'w',encoding='utf-8',newline='').write(t)
rate=[]
def r(a,b,n=1):
    global t
    if t.count(a)!=n: rate.append((t.count(a),a[:110])); return
    t=t.replace(a,b)
def ligne(debut, neuf):
    global t
    if t.count(debut)!=1: rate.append((t.count(debut),debut[:110])); return
    i=t.index(debut); j=t.index("\n",i); t=t[:i]+neuf+t[j:]
# ---- gaine rose avant : bout coupe triangule sur 872 et 880
t=ouvre('neuf/durites.py')
r("([V(5.30, 13.10, 56.05), V(4.90, 13.12, 55.55), V(4.30, 13.10, 54.95), V(3.60, 13.05, 54.55), V(2.4, 12.95, 54.45), V(.2, 12.65, 54.95), V(-1.8, 12.36, 56.2),","([V(4.90, 12.74, 55.38), V(4.50, 12.88, 54.92), V(3.75, 13.08, 54.20), V(3.0, 13.30, 53.45), V(2.0, 13.34, 53.05), V(.5, 13.14, 53.30), V(-1.2, 12.70, 54.70),")
r("V(6.0, 12.95, 56.65), V(5.20, 13.10, 55.93)]","V(5.75, 12.78, 56.40), V(4.99, 12.72, 55.47)]")
garde('neuf/durites.py',t); print('durites',rate); rate.clear()
# ---- alternateur : rebord avant du carter jusqu'a s 53.96, bornier pose dessus
t=ouvre('neuf/alternateur.py')
r("(54.42, 1.2), (54.42, 2.53), (54.44, 2.60), (54.49, 2.65), (54.56, 2.66), (56.16, 2.66)","(54.42, 1.2), (54.42, 2.54), (54.24, 2.555), (54.22, 2.60), (54.25, 2.645), (54.33, 2.66), (56.16, 2.66)")
r("l(*polaire(2.42, 96 + 7.2 * i), 54.58)","l(*polaire(2.42, 96 + 7.2 * i), 54.36)")
garde('neuf/alternateur.py',t); print('alternateur',rate); rate.clear()
# ---- miroir et boitier
t=ouvre('neuf/divers.py')
r('"ruban_brun").T(M) + aux(chc(.13)','"or_verin").T(M) + aux(chc(.13)')
i=t.index("    # miroir [F] (vues 865 et 872)"); j=t.index("\n\n",i) if "\n\n" in t[i:] else len(t)
t=t[:i]+'''    # miroir [F] (vues 865 et 872) : languette vert pale a bout rond, glace, deux vis en haut, une en bas ; marquage illisible sur la photo, laisse illisible
    # sa place se lit sur les photos ; l'ame de la poutre descendant ici plus bas que sur l'avion, il est tenu devant elle par deux entretoises [E], la pointe devant le boitier
    k = .93; M = repere(np.array([2.66, 13.90, A_S - 61.14]), (1, 0, 0), norme(np.array([0, -.955, -.297]))); c = adouci([(k * a, k * b) for a, b in ((-1.18, -.68), (-1.18, .68), (.62, .68), (1.18, .40), (1.18, -.40), (.62, -.68))], [.22, .22, .55, .46, .46, .55])
    p = p + bloc(c, -.055, .055, .022, "vert_pale").T(M) + bloc(rect(1.25, .86, .04, -.12, 0), .054, .066, .004, "interieur_noir").T(M) + bloc(rect(1.20, .81, .03, -.12, 0), .06, .074, .004, "acier_poli").T(M) + aux(bombee(.08, "visserie", 9), [(-.91, -.41), (-.91, .41), (.82, 0)], .055).T(M)
    p = p + somme([boite((x - .020, x + .020), (y, y + l), (.050, .058), "interieur_noir").T(M) for x, L in ((-.96, ((-.24, .12), (-.08, .15), (.10, .13))), (-.875, ((-.19, .09), (-.06, .08), (.05, .14)))) for y, l in L])
    return p + aux(revolution([(-.43, .12), (-.05, .12)], 10, "visserie"), [(-.91, -.41), (-.91, .41)], 0).T(M)
'''+t[j:]
garde('neuf/divers.py',t); print('divers',rate, repr(t[-160:])); rate.clear()
# ---- plaque Plane Power
t=ouvre('src/decors.py')
ligne('    dict(nom="etiquette_alternateur", sur="ALTERNATEUR_SECOURS"','    dict(nom="etiquette_alternateur", sur="ALTERNATEUR_SECOURS", o=s_(12.84 + 2.66 * .7071, 5.37 - 2.66 * .7071, 54.53), n=(.7071, -.7071, 0), x=(-.7071, -.7071, 0), l=2.33, h=1.04, rug=.32, met=.35),')
i=t.index("    def etiquette_alternateur(d):"); j=t.index("    def etiquette_compresseur(d):"); print(repr(t[i:i+60]), t[j-6:j].count("\n"))
t=t[:i]+'''    def etiquette_alternateur(d):
        """Plaque argentee a coins ronds [F] (vues 877 et 892) : logo, trois champs vides, nom du constructeur. Dessinee a plat sur 2.41 po, puis resserree vers les bords : elle fait 52 degres du carter de R 2.66."""
        L, R = 2.41, 2.66; im = toile(dict(d, l=L), (150, 153, 152, 255)); dr = ImageDraw.Draw(im); q = PPP * E; dr.rounded_rectangle((.012 * q, .012 * q, (L - .012) * q, (d["h"] - .012) * q), .13 * q, fill=(208, 211, 209, 255))
        ecrit(dr, .24, .31, "Power", f("ariblk.ttf" if os.path.exists(os.path.join(POL, "ariblk.ttf")) else B, .30), noir, "lm"); dr.text((.30 * q, .155 * q), "Plane", font=f("arialbi.ttf", .24), fill=(208, 211, 209, 255), stroke_width=round(.014 * q), stroke_fill=noir, anchor="lm")
        for i, a in enumerate(("MODEL NO.", "SERIAL NO.", "CUST. NO.")):
            y = .53 + .155 * i; dr.rectangle((.05 * q, (y - .062) * q, (L - .09) * q, (y + .062) * q), outline=noir, width=round(.011 * q)); ecrit(dr, .085, y, a, f(B, .116), noir, "lm"); dr.line((.80 * q, (y - .062) * q, .80 * q, (y + .062) * q), fill=noir, width=round(.011 * q))
        ecrit(dr, .27, .966, "HARTZELL ENGINE TECHNOLOGIES", f("times.ttf" if os.path.exists(os.path.join(POL, "times.ttf")) else A, .112), noir, "lm")
        w = round(d["l"] * q); x = (np.arange(w) + .5) / w * d["l"] - d["l"] / 2; k = np.clip(np.round((R * np.arcsin(x / R) / L + .5) * im.width - .5), 0, im.width - 1).astype(int); return Image.fromarray(np.asarray(im)[:, k])

'''+t[j:]
garde('src/decors.py',t); print('decors',rate)

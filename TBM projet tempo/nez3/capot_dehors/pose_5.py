# avis du contradicteur : goutte polie et en place, vis de levre, loquets 4,45, drains accoles, vis du ventre, joint avant, volet sans charniere, col sans vis, 960 droit
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/capot_dehors/src/"
def lit(n): t=open(D+n,encoding="utf-8",newline="").read(); return t.replace("\r\n","\n"),("\r\n" if "\r\n" in t else "\n")
def ecrit(n,t,nl): open(D+n,"w",encoding="utf-8",newline="").write(t.replace("\n",nl))
def rem(t,a,b,k=1): assert t.count(a)==k,(t.count(a),a[:90]); return t.replace(a,b)
t,nl=lit("pieces_capot.py")
# goutte
t=rem(t,'ouvert vers l\'arriere, peint comme le capot [P] : saillie de 0,45 in relevee sur 98wab3 et 09juco."""','ouvert vers l\'arriere, en tole polie ; saillie de 0,45 in [P] (09juco, N330KT)."""')
t=rem(t,'S0, S1, Y0, l, h, e = 59.00, 60.80, -.30, .785, .45, .060','S0, S1, Y0, l, h, e = 58.60, 60.40, -.30, .785, .45, .060')
t=rem(t,'M.append("interieur_noir" if i > 7 else EXT)','M.append("interieur_noir" if i > 7 else "inox_poli")')
t=rem(t,'-.035, .02, EXT, 0)','-.035, .02, "inox_poli", 0)')
# levre
t=rem(t,'m = 156                                                # [P] une rangee de rivets affleurants devant la bague, au pas de 0,6 in','m = 76                                                 # une rangee de rivets affleurants devant la bague')
t=rem(t,'revolution([(-.012, .112), (.007, .108), (.002, .086), (.004, .0)], 8, "levre_interieure")','revolution([(-.012, .125), (.006, .122), (.006, .098), (.000, .090), (.004, .0)], 10, "levre_interieure")')
t=rem(t,'k = 40                                          # vis de fixation sur le pourtour','k = 90                                          # vis de fixation sur le pourtour, au pas de 0,62 in [V] (video, 18:17 : 0,60 a 0,69)')
# loquets 4,45 in
t=rem(t,'Loquet affleurant de 116 x 23 mm [P]','Loquet affleurant de 113 x 23 mm [P]')
t=rem(t,'L, H, f = 2.275, .46, "inox"; p = Piece()','L, H, f = 2.22, .46, "inox"; p = Piece()')
t=rem(t,'lame(g + [-1.19], .035, .12, -.020, .02, f) + lame([.51, 1.3] +','lame(g + [-1.165], .035, .12, -.020, .02, f) + lame([.50, 1.27] +')
t=rem(t,'lame([-1.175, 0, .495], .035, .12, -.012, .02, "rouge_vif") + lame([-1.155, 0, .475],','lame([-1.15, 0, .485], .035, .12, -.012, .02, "rouge_vif") + lame([-1.13, 0, .465],')
t=rem(t,'for a in (-2.06, 2.06) for b in (-.375, .375)]','for a in (-2.01, 2.01) for b in (-.375, .375)]')
t=rem(t,'(-2.12, 0, 2.12), lambda a: -.40','(-2.07, 0, 2.07), lambda a: -.40')
# drains accoles
t=rem(t,'.T(au_ventre(13.25, -63.95))','.T(au_ventre(14.22, -65.12))')
assert t.count('au_ventre(13.50, -64.87)')==2; t=t.replace('au_ventre(13.50, -64.87)','au_ventre(14.22, -64.63)')
t=rem(t,"[P] mat et tube replaces sur 98wab3 et N330KT (tube a x 13,4 et a -65,2, a 0,4 in pres), devant la vis de la platine de sortie ; purge : profondeur a 0,5 in pres au mieux.","[P] tube a a -64,65 et mat juste derriere, accoles (N330KT, N960DH, F-HAHF, a 0,4 in pres) ; purge : profondeur a 0,5 in pres au mieux.")
# vis du ventre et du joint arriere
t=rem(t,'QUARTS = (-45.45, -53.3, -61.7, -70.2)                                                                       # vis quart de tour le long des joints longitudinaux','QUARTS = (-46.9, -54.7, -62.7, -71.0)                                                                        # vis quart de tour le long des joints longitudinaux [P] (F-HAHF et N330KT, a 0,4 in pres)')
t=rem(t,'for y in (-9.05, -17.35, -22.6):','for y in (-9.05, -17.35 if c > 0 else -18.80, -22.6):')
# joint avant gauche : 0,5 in plus en avant dans l'arrondi bas
t=rem(t,'[34.97, 35.26, 35.35, 35.26, 34.97, 34.32, 33.93, 33.5, 33.05, 32.62, 32.24, 31.95, 31.76, 31.65, 31.61, 31.58, 31.55]),','[34.97, 35.26, 35.35, 35.26, 34.97, 34.32, 33.81, 33.19, 32.57, 32.18, 31.98, 31.86, 31.74, 31.65, 31.61, 31.58, 31.55]),')
# col : flanc lisse
a=t.index('        for x, js in ((6.45, (5, 11)), (6.35, (18,))):'); b=t.index('    p.angle = 50.0; return p\n',a); t=t[:a]+t[b:]
t=rem(t,'flancs peints, avec une couture fine et trois fixations par cote."""','flancs peints, avec une seule couture fine par cote."""')
# decoupe d'echappement : allongee en haut vers l'arriere
t=rem(t,'DEC_S, DEC_Y, DEC_R = 14.2, .12, 4.33\n','DEC_S, DEC_Y, DEC_R = 14.2, .12, 4.33\nrayon_dec = lambda a: DEC_R + .60 * np.exp(-((a - .82) / .50) ** 2)                 # [P] bord arriere haut allonge : 4,88 a 5,02 in du centre a 47 deg (N330KT, N960DH, N961PG)\n')
t=rem(t,'extrusion(cercle(-(A_S - DEC_S), DEC_Y, DEC_R, 72),','extrusion([(-(A_S - DEC_S) + float(rayon_dec(a)) * math.cos(a), DEC_Y + float(rayon_dec(a)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)],')
t=rem(t,'P.append(ny(DEC_S + (DEC_R - .02) * math.cos(a), DEC_Y + (DEC_R - .02) * math.sin(a), c, .06))','r_ = float(rayon_dec(a)) - .02; P.append(ny(DEC_S + r_ * math.cos(a), DEC_Y + r_ * math.sin(a), c, .06))')
ecrit("pieces_capot.py",t,nl)
t,nl=lit("pieces_alentour.py")
t=rem(t,'aux(rivet(.09), [(x, y) for y in (-2.25, 2.35) for x in np.arange(-5.6, 5.7, 1.4)], .02).finition(n_).T(_rampe())','aux(rivet(.08), [(x, -2.25) for x in np.linspace(-5.6, 5.6, 10)] + [(c_ * 5.75, y) for c_ in (-1, 1) for y in np.linspace(-1.3, 2.3, 5)], .02).finition("noir_satin").T(_rampe())')
t=rem(t,'''    p = p + somme([tige(x - .55, x + .55, .17, 10, n_).T(_rampe(-2.62, .12) @ rot("Y", 90)) for x in (-5.0, -1.7, 1.7, 5.0)]) + (tige(-7.9, xc, .10, 10, n_) + tige(xc, xv + .22, .10, 10, "acier_usine")).T(_rampe(-2.62, .12) @ rot("Y", 90))
''','''    p = p + (tige(-7.9, -xc, .10, 10, "acier_usine") + tige(xc, xv + .22, .10, 10, "acier_usine")).T(_rampe(-2.62, .12) @ rot("Y", 90))      # charniere noyee dans la rampe : aucun gond visible au fond du conduit [V]
''')
ecrit("pieces_alentour.py",t,nl)
t,nl=lit("decors.py")
t=rem(t,'y=-17.00, l=4.40, h=1.61,','y=-17.00, l=4.40, h=1.66,'); t=rem(t,'cadre a coins vifs de 4,32 x 1,53 in','cadre a coins vifs de 4,32 x 1,58 in'); t=rem(t,'(m + .235 + .27 * i) * q','(m + .235 + .278 * i) * q'); ecrit("decors.py",t,nl)
t,nl=lit("peindre_moteur.py")
t=rem(t,'ds = np.where(x > 0, s - 51.72, 61.50 - s); pente = np.where(x > 0, .080, -.080); v = y - np.where(x > 0, 2.286, 3.068) - pente * ds;','ds = np.where(x > 0, s - 51.72, 60.90 - s); pente = np.where(x > 0, .080, -.080); v = y - np.where(x > 0, 2.286, 3.568) - pente * ds;'); ecrit("peindre_moteur.py",t,nl); print("ecrit")

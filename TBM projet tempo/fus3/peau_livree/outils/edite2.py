D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/peau_livree/src/"
def lot(f, R):
    s=open(D+f,encoding="utf-8",newline="").read()
    for a,b in R:
        assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(D+f,"w",encoding="utf-8",newline="").write(s); print(f,"ok",len(R))
lot("dessins_fus_equipements.py",[
 ("    # ---- reperes jaunes : petites etoiles trapues a cinq pointes, .39 x .52 po (contour ajuste sur N14NX a 41 points par pouce)\n    for i in range(1, 7):\n        t = Toile(.42, .72); E1 = [(0, .275), (.055, .135), (.195, .045), (.115, -.06), (.125, -.25), (0, -.17)]; t.poly(E1 + [(-x, y) for x, y in E1[4:0:-1]], jaune); t.garde(\"point_jaune_%d\" % i)",
  "    # ---- reperes jaunes : petites fleches trapues, pointe en haut, .39 x .52 po (contour ajuste sur N14NX a 41 points par pouce) ; les deux du joint du capot, plus petites, .37 x .46 po (N330KT) ; jaune citron (N330KT)\n    citron = (245, 225, 60, 255)\n    for i in range(1, 7):\n        t = Toile(.42, .72); kx, ky = (.95, .88) if i < 3 else (1.0, 1.0); E1 = [(x * kx, y * ky) for x, y in [(0, .275), (.055, .135), (.195, .045), (.115, -.06), (.125, -.25), (0, -.17)]]; t.poly(E1 + [(-x, y) for x, y in E1[4:0:-1]], citron); t.garde(\"point_jaune_%d\" % i)\n\n    # ---- numero de serie peint sous la plaque du constructeur (gauche) et sous la plaque d'immatriculation (droite) : capitales etroites blanches, comme N14NX et F-HAHF ; quatre zeros, chiffres d'essai\n    for c, l, h in ((\"g\", 2.70, .66), (\"d\", 2.05, .50)):\n        t = Toile(l + .10, h + .10); f = police(N, h); s_ = \"N°0000\"; W_ = f.getlength(s_) / q; t.texte(-l / 2, 0, s_, f, blanc, \"lm\", (l - W_) / (len(s_) - 1)); t.garde(\"numero_\" + c)"),
])

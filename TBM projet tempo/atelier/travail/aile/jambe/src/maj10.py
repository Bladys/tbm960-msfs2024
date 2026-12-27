# suite de la reduction
F='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_jambe.py'
s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
r('q = q + revolution([(0, 0), (0, .125), (.10, .125), (.125, .10), (.125, 0)], 10, "bronze").T(xv(1.35','q = q + revolution([(0, 0), (0, .125), (.105, .125), (.125, .10), (.125, 0)], 8, "bronze").T(xv(1.35')
r("def coq(profil, n, fin, **k): return rz([(profil[0][0], RI)] + list(profil) + [(profil[-1][0], RI)], n, fin, ferme=True, **k)","def coq(profil, n, fin, **k): return rz([(profil[0][0], RI)] + list(profil) + [(profil[-1][0], RI)], n, fin, **k)      # ouvert au dedans, contre la tige")
for n in ("VERIN_CORPS","VERIN_TUBE","VERIN_BAGUES"):
    i=s.index('    a("%s",'%n); j=s.index('\n',i); assert s[j-1]==')'; s=s[:j-1]+', ouvert=1)'+s[j:]
r("# ouvert=1 : bagues et raccords enfiles sur un tuyau, leurs bords sont noyes dedans","# ouvert=1 : bagues, raccords et corps de verin enfiles sur un tuyau ou une tige, leurs bords sont noyes dedans")
r("arc(0, 1.315, t, 360 - t, 34), .80,","arc(0, 1.315, t, 360 - t, 24), .80,"); r("q = oeil(arc(LV, R, -a, a, 36)","q = oeil(arc(LV, R, -a, a, 25)")
r("for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)]]).T(MV_ @ PZX)","for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)]]).T(MV_ @ PZX)")
r("k = int(L_[-1] / .15); d = np.linspace(0, L_[-1], k + 1);","k = int(L_[-1] / .165); d = np.linspace(0, L_[-1], k + 1);")
r('q = q + revolution([(-.02, 0), (-.02, .25), (.02, .25), (.04, .215), (.12, .19), (.17, .11), (.18, 0)], 12, "anodise_noir", seuil=50).T(PATTE @ tra(x, -h, 0)) + six_pans(.32, .13, fin="visserie").T(PATTE @ tra(x, -h, -.57) @ rot("X", 180))','q = q + revolution([(-.02, 0), (-.02, .25), (.03, .25), (.05, .215), (.12, .18), (.17, 0)], 12, "anodise_noir", seuil=50).T(PATTE @ tra(x, -h, 0))')
r('l / 2, r * .97)], 16, fin)','l / 2, r * .97)], 14, fin)')
r('"JAMBE_FUT", 7900','"JAMBE_FUT", 7400'); r('"JAMBE_FOURCHE", 3300, M=ME','"JAMBE_FOURCHE", 3000, M=ME')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')

# $PY edporte.py <source> <sortie> : les seules lignes de pieces6_porte.py changees par la version 5 (joint de la glace de porte regulier, sans languettes) ; a rejouer si le module a change entre-temps
import sys
s=open(sys.argv[1],encoding="utf-8",newline="").read(); nl="\r\n" if "\r\n" in s else "\n"; s=s.replace("\r\n","\n")
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
def bloc(a,b,t):
    global s; assert s.count(a)==1 and s.count(b)>=1; i=s.index(a); j=s.index(b,i); s=s[:i]+t+s[j:]
r("m = m + appui_pattes(PR.ebrasement()).etiquette(HAUT)","m = m + PR.ebrasement().etiquette(HAUT)")
bloc("PATTES = (","PJ = 1.6",'''def joint_glace(nom, d0, prof_glace, larg=6.6, h=3.6):
    """cordon noir d'epaisseur constante au bord de la glace : part sous le bout de l'ebrasement (a d0 mm sous la peau), bombe de h, et se pose sur la glace (face interieure a prof_glace mm). Le meme sur tout le tour : TAB_SUPPORT disparait quand la tablette est rangee (TBM960_TABLETTE.xml), donc rien de creuse au droit de ses languettes ; sur la glace de porte h = 2,3 : elles passent par-dessus."""
    v = K.verre(nom); l = v.stations(24, 5.0); q, n = v.a(l), v.normale(l); z = min(d0, prof_glace + 3.0); p = [(1.4, z + .1)] + [(-larg * f, prof_glace + (z - prof_glace) * (1 - f) + h * math.sin(math.pi * min(1, .08 + .92 * f)) ** .75) for f in (0, .2, .5, .82)] + [(-larg, prof_glace - .3)]
    P = np.stack([K.exterieur(q + n * (a / IN), d) for a, d in p]); return nappe(P, NOIR, K.normale(q)[None].repeat(len(p), 0), True)


''')
r('joint_glace("vitre_porte", 12.0, 9.2)','joint_glace("vitre_porte", 12.0, 9.2, h=2.3)')
open(sys.argv[2],"w",encoding="utf-8",newline="").write(s.replace("\n",nl)); print("ok",sys.argv[2])

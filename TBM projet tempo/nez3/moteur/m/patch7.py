import io
D='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/moteur/src/'
def f(n,subs):
    s=io.open(D+n,encoding='utf-8',newline='').read()
    for a,b in subs: assert s.count(a)==1,(n,s.count(a),a[:100]); s=s.replace(a,b)
    io.open(D+n,'w',encoding='utf-8',newline='').write(s); print(n,len(subs))
f('pieces_moteur.py',[
('P(153, 9.15, 43.0), P(149, 9.4, 44.0), P(147, 9.5, 44.9)], .165, (.40,))','P(153, 9.15, 43.0), P(149, 9.42, 44.0), P(147.5, 9.6, 44.9), P(147, 9.8, 45.8), pe(-8.55, 5.55, 46.5), pe(-8.607, 4.9, 46.6)], .165, (.35,))'),
('for th, R, e, d in ((147, 9.5, 44.9, (0, -.5, -1)), (207, 9.4, 42.2, (0, 0, -1))):','for th, R, e, d in ((207, 9.4, 42.2, (0, 0, -1)),):'),
('.T(repere(P(163, 9.0, 46.6), (0, 1, 0)))\n','.T(repere(P(163, 9.0, 46.6), (0, 1, 0)))      # [P] au bout du rameau superieur ; un fil mince le relie au connecteur du rameau inferieur\n    fil([pe(-8.607, 2.75, 46.6), P(170, 8.82, 46.55), P(180, 8.82, 46.3), P(192, 9.05, 45.6), P(200, 9.3, 44.8), P(205, 9.42, 44.0), P(207, 9.4, 43.5)], .09, fin="gaine_noire")\n'),
])

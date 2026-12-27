p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:130]))
    s=s.replace(a,b)
r('''    pl = bloc(rect(1.80, 5.30, .22, 86.84, -16.05), -.03, .075, .025, KAKI); q = vis_croix(.14, .03, VISS); return somme(P) + (pl + somme([q.T(tra(86.84 + u, -16.05 + w, .075) @ rot("Z", 40 * u + 30 * w)) for u in (-.68, .68) for w in (-2.4, 2.4)])).T(MPD)
''','''    return somme(P)


def platine():
    """Platine vissee sur la paroi droite, par-dessus le laçage : elle porte les raccords des flexibles du verin [E]."""
    q = vis_croix(.14, .03, VISS); return (bloc(rect(1.80, 5.30, .22, 86.84, -16.05), -.03, .075, .025, KAKI) + somme([q.T(tra(86.84 + u, -16.05 + w, .075) @ rot("Z", 40 * u + 30 * w)) for u in (-.68, .68) for w in (-2.4, 2.4)])).T(MPD)
''')
r('''"[V] paroi droite ; plafond et gauche [E]", (0, 10, -9), 95, densite=1.2, niv=2),
''','''"[V] paroi droite ; plafond et gauche [E]", (0, 10, -9), 75, densite=1.2, niv=2),
        d(platine(), "PUITS_PLATINE", "Platine vissée qui porte les raccords des flexibles du vérin, sur la paroi droite", "[E]", (-4, 5, -9), densite=1.0, niv=3),
''')
s=s.replace("par-dessus le laçage","par-dessus le lacage")
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")

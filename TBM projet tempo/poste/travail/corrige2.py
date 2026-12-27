f = "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils/comportements.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r('''("IDLE_ANIM_PERCENT", "64.1"), ("IDLE_GATE_DIRECTION", "Both")]
''', '''("IDLE_ANIM_PERCENT", "64.1"), ("IDLE_GATE_DIRECTION", "Both"),
         ("FORWARD_INC_DEC_TO_IE", "False"), ("ON_INCREASE", CRAN % ("<", "+", "min", ">", "Inc")), ("ON_DECREASE", CRAN % (">", "-", "max", "<", "Dec"))]
''')
r('note="Manette : cran au ralenti, relâcher puis reprendre pour passer en inversion. Elle suit l\'axe du joueur et ne lui renvoie rien")', 'note="Manette : cran au ralenti (20 % de la course), pour la souris et la roulette ; relâcher puis reprendre une demi-seconde après pour passer en inversion. Elle suit l\'axe du joueur et ne lui renvoie rien")')
r('''ROUVRE = f"''', '''# cran de la roulette au ralenti : on s'y arrete, il faut une demi-seconde sans roulette pour le franchir
CRAN = HEURE + " (O:TBM960_CRAN_HEURE) - abs sp1 " + HEURE + " (>O:TBM960_CRAN_HEURE) (B:ENGINE_THROTTLE_1, percent over 100) sp0 l0 0.2 %s l0 0.2 - abs 0.0005 > and if{ l0 0.04 %s 0.2 %s (>B:ENGINE_THROTTLE_1_Set) } els{ l0 0.2 %s l0 0.2 - abs 0.0005 > and l1 0.5 > or if{ 1 (>B:ENGINE_THROTTLE_1_%s) } }"
ROUVRE = f"''')
r('''[f"5 {E('SELECTEUR_CMD')} 0 {E('FUEL_T')} {ROUVRE}", f"5 {E('SELECTEUR_CMD')} 0 {E('FUEL_T')} {ROUVRE}", f"1 {E('ARRET_POSTE')}"], "PEDESTAL",
          note="Sélecteur : gauche, droite, fermé. Sur FUEL SEL AUTO il change tout seul de réservoir")''', '''[f"5 {E('SELECTEUR_CMD')} 0 {E('FUEL_T')} {HEURE} {E('SELECTEUR_HEURE')} {ROUVRE}"] * 2 + [f"{HEURE} {L('SELECTEUR_HEURE')} - abs 1.5 < if{{ 1 {E('SELECTEUR')} }} els{{ 1 {E('ARRET_POSTE')} }}"], "PEDESTAL",
          note="Sélecteur : gauche, droite, fermé. Sur FUEL SEL AUTO il change tout seul de réservoir. OFF n'est accepté qu'une seconde et demie après le dernier changement : un cran de roulette de trop ne coupe pas le moteur")''')
r('''("VAR_TYPE", "L:1"), ("VAR_NAME", "TBM960_LUM_PANNEAU")]''', '''("VAR_TYPE", "L:1"), ("VAR_NAME", "TBM960_LUM_PANNEAU"), ("IE_INCREMENT", "5")]''')
open(f, "w", encoding="utf-8", newline="\n").write(t)
f = "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils/simule.py"; t = open(f, encoding="utf-8").read()
r('''        elif n.startswith("THROTTLE") or n == "AUTOPILOT_OFF": pass''', '''        elif n == "THROTTLE1_SET": A["gaz"] = v / 16384 * 100
        elif n == "AUTOPILOT_OFF": pass''')
r('''V["A:FLAPS HANDLE INDEX, number"] = float(a["volets"]);''', '''V["A:FLAPS HANDLE INDEX, number"] = float(a["volets"]); V["A:GENERAL ENG THROTTLE LEVER POSITION:1, position 16k"] = a["gaz"] / 100 * 16384;''')
r('''                if P["val"]:
                    o, r = s.v.o, rpn2.Rpn(); r.v = s.v; s.v.o = q.o
                    x = r.execute(P["val"]); s.v.o = o
                    if x: dict.__setitem__(s.v, "B:" + i, x[-1])''', '''                if P["val"]:
                    o, r = s.v.o, rpn2.Rpn(); r.v = s.v; s.v.o = q.o
                    x = r.execute(P["val"]); s.v.o = o
                    if x:
                        dict.__setitem__(s.v, "B:" + i, x[-1])
                        if P["unite"] == "position 16k": dict.__setitem__(s.v, "B:" + i + ", percent over 100", x[-1] / 16384); dict.__setitem__(s.v, "B:" + i + ", percent", x[-1] / 163.84)''')
r('''            for v in directs(p, "Value"): P["val"]''', '''            P["unite"] = "".join(un(x.txt) for v in directs(p, "Value") for x in directs(v, "Units")).lower()
            for v in directs(p, "Value"): P["val"]''')
r('alias={}, bulle="")', 'alias={}, bulle="", unite="")')
open(f, "w", encoding="utf-8", newline="\n").write(t)
f = "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils/scenarios.py"; t = open(f, encoding="utf-8").read()
r('''TOUT = dict(positions=positions,''', '''def manette():
    v = piste(); L = []
    def tourne(ev, n, pause=.1): return [round(v.A["gaz"], 1) for _ in range(n) if not (v.clic("MANETTE", ev), v.attend(pause))[1]]
    a = tourne("WheelUp", 4); print("    ralenti, roulette vers l'avant x4 :", a, v.pct("MANETTE")); dit(a == [5, 10, 15, 20], "chaque cran de roulette vaut 5 % de gaz"); b = tourne("WheelDown", 8); print("    roulette vers l'arriere x8 :", b); dit(b[3:] == [0] * 5, "la roulette s'arrete au ralenti"); v.attend(1); dit(abs(v.pct("MANETTE")["POSTE_GAZ"] - 64.1) < .1 and v.pct("GACHETTE")["POSTE_GACHETTE"] == 0, "ralenti : manette a 64,1 % de sa course")
    c = tourne("WheelDown", 7); print("    apres une pause, vers l'arriere x7 :", c, v.pct("MANETTE")); dit(c[-1] == -25 and v.pct("MANETTE")["POSTE_GAZ"] == 0 and v.pct("GACHETTE")["POSTE_GACHETTE"] == 100, "inversion jusqu'a -25 %, gachette levee"); d = tourne("WheelUp", 8); print("    vers l'avant x8 :", d); dit(d[-1] == 0, "retour bloque au ralenti"); v.A["gaz"] = 73.; v.attend(1); dit(abs(v.pct("MANETTE")["POSTE_GAZ"] - (64.1 + 35.9 * .73)) < .2, "axe du joueur a 73 %% : la manette suit (%s)" % v.pct("MANETTE")); t = v.t; v.attend(5); dit(not [x for x in v.ordres(t) if "THROTTLE" in x[1]], "rien n'est renvoye a l'axe")


def molette_selecteur():
    v = a_la_main(); v.attend(3); a = []
    for _ in range(4): v.clic("SELECTEUR_CARBURANT", "WheelUp"); v.attend(.1); a.append(v.cmd("SELECTEUR"))
    print("    quatre crans vite :", a); dit(a == [1, 1, 1, 1] and v.A["comb"] == 1, "roulette trop rapide : le selecteur s'arrete a droite, le moteur tourne"); v.attend(2); v.clic("SELECTEUR_CARBURANT", "WheelUp"); v.attend(1); dit(v.cmd("SELECTEUR") == 2 and v.A["vanne"] == 0, "un cran de plus apres une pause : ferme"); v.attend(1); v.clic("SELECTEUR_CARBURANT", "WheelDown"); v.attend(1); print("   ", etat(v)); dit(v.cmd("SELECTEUR") == 1 and v.A["vanne"] == 1, "rouvert aussitot : la vanne se rouvre tant que Ng depasse 50 %") if v.A["ng"] > 40 else print("    Ng trop bas pour rouvrir")


TOUT = dict(positions=positions, manette=manette, molette_selecteur=molette_selecteur,''')
open(f, "w", encoding="utf-8", newline="\n").write(t)

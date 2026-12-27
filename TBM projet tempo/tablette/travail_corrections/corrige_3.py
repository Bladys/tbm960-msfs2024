# -*- coding: utf-8 -*-
"""Retouches apres les premiers essais. Chaque retouche deja faite est passee. usage : corrige_3.py <dossier ecran2>"""
import os, sys
R = sys.argv[1]
def rempl(nom, L, dossier="source"):
    p = os.path.join(R, dossier, nom); s = open(p, encoding="utf-8", newline="").read(); n = "\r\n" if "\r\n" in s else "\n"; k = 0
    for a, b in L:
        a, b = a.replace("\n", n), b.replace("\n", n)
        if b in s and (a not in s or a in b): continue
        assert s.count(a) == 1, "%s : %d fois : %s" % (nom, s.count(a), a[:120]); s = s.replace(a, b); k += 1
    if k: open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p)
    print(nom, k, "retouches")

rempl("2c_pistes.js", [
 ("			const LECTURE_PROCHE = 3000;", "			const GARDE = 30000;            /* ms pendant lesquelles un terrain en retard est encore attendu : l'erreur est deja rendue, mais il servira a la demande suivante */\n			const LECTURE_PROCHE = 3000;"),
 ("ident: ident }, DELAI).catch(e => {", "ident: ident }, GARDE).catch(e => {"),
 ("						return demander(s, DELAI);\n", "						return demander(s, GARDE);\n"),
 # la montee ne change pas la distance : ses remarques passent en dernier
 ("			r.roulage = t.roulage;\n			r.d50 = t.d50;\n", "			r.roulage = t.roulage;\n			r.d50 = t.d50;\n			const montee = [];      /* remarques sur la montee : apres celles qui touchent la distance */\n"),
 ("if (P.montee.garde.length) { r.notes.push(", "if (P.montee.garde.length) { montee.push("),
 ("else { r.notes.push(separateur ? \"No climb rate", "else { montee.push(separateur ? \"No climb rate"),
 ("if (P.remise.garde.length) { r.notes.push(", "if (P.remise.garde.length) { montee.push("),
 ("else { r.notes.push(separateur ? \"No go-around", "else { montee.push(separateur ? \"No go-around"),
 ("[O 4.5.27] */\n", "[O 4.5.27] */\n			r.notes = r.notes.concat(montee);\n"),
])
rempl("1_base.js", [
 ("""		let arme = false, traite = false, fin = -1e9;
		const lache = () => { arme = false; e.removeAttribute("appui"); };
		const agir = () => { lache(); if (!vite && montre() - fin < 250) { return; } try { action(); } finally { fin = montre(); } };
		/* traite : le "click" qui suit fait partie du meme appui */
		e.addEventListener("mousedown", () => { traite = montre() < sourd; arme = !traite; if (arme) { e.setAttribute("appui", "oui"); } });
		e.addEventListener("mouseup", () => { if (arme) { traite = true; agir(); } });
		e.addEventListener("mouseleave", lache);
		e.addEventListener("click", () => { if (traite) { traite = false; return; } if (montre() >= sourd) { agir(); } });
""", """		let arme = false, fin = -1e9, suite = -1e9;
		const lache = () => { arme = false; e.removeAttribute("appui"); };
		const agir = () => { lache(); if (!vite && montre() - fin < 250) { return; } try { action(); } finally { fin = montre(); } };
		e.addEventListener("mousedown", () => { arme = montre() >= sourd; if (arme) { e.setAttribute("appui", "oui"); } });
		/* suite : le "click" qui vient juste apres le relachement fait partie du meme appui, meme ignore */
		e.addEventListener("mouseup", () => { if (arme) { agir(); } suite = montre() + 300; });
		e.addEventListener("mouseleave", lache);
		e.addEventListener("click", () => { if (montre() < suite) { suite = -1e9; return; } if (montre() >= sourd) { agir(); } });
"""),
])
rempl("2d_vol.js", [
 ("""	const PERSONNE_MINI = 90;                         /* lb [E] : en dessous, ce qui est sur un siege n'est pas compte comme une personne */
""", """	const PERSONNE_MINI = 90;                         /* lb [E] : en dessous, le bouton - vide le siege copilote d'un coup, et une moyenne de plan n'est pas prise pour la masse du pilote. Ne sert jamais a oublier quelqu'un */
"""),
])

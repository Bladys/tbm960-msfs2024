# -*- coding: utf-8 -*-
"""Corrections de la tablette venues des essais dans le jeu, sur les morceaux du source. usage : corrige_jeu.py <dossier qui contient source/>   S'arrete si un passage manque.
1. Carburant : FUELSYSTEM TANK QUANTITY se LIT sans les 4,5 gal inutilisables et s'ECRIT avec [mesure le 24/12/2026 : 84,05 ecrits, 79,55 relus ; FUELSYSTEM TANK TOTAL QUANTITY 84,05].
2. Plan pour six personnes : l'avion a six places, pilote compris ; le pilote est l'une d'elles, sinon une personne reste sans siege.
3. Onglet Landing encore vide : rempli avec le plan importe, comme l'est Takeoff.
4. Reservoirs affiches partout en carburant utilisable. 5. Avion charge hors des limites : alarme ambre, au sol."""
import os, sys
D = os.path.join(sys.argv[1], "source")
def rempl(nom, L):
    p = os.path.join(D, nom); s = open(p, encoding="utf-8", newline="").read(); n = "\r\n" if "\r\n" in s else "\n"
    for a, b in L:
        a, b = a.replace("\n", n), b.replace("\n", n); assert s.count(a) == 1, "%s : %d fois : %s" % (nom, s.count(a), a[:90]); s = s.replace(a, b)
    open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p); print("corrige", nom, len(L))
rempl("2d_vol.js", [
 ("	/* carburant utilisable d'un reservoir, a partir de ce que dit le jeu */\n	const utilisable = V => Math.max(0, V.gauche - INUTILISABLE) + Math.max(0, V.droite - INUTILISABLE);",
  "	/* le jeu LIT le carburant utilisable (FUELSYSTEM TANK QUANTITY) mais l'ECRIT avec les 4,5 gal inutilisables de chaque reservoir [mesure : 84,05 ecrits, 79,55 relus] */\n	const utilisable = V => Math.max(0, V.gauche) + Math.max(0, V.droite);"),
 ("const x = i ? V.droite : V.gauche; if (Math.abs(x - g) > 0.5) { r.push((i ? \"Right tank \" : \"Left tank \") + volume(x) + \", not \" + volume(g)); }", "const x = i ? V.droite : V.gauche, u = g - INUTILISABLE; if (Math.abs(x - u) > 0.5) { r.push((i ? \"Right tank \" : \"Left tank \") + volume(x) + \", not \" + volume(u)); }"),
 ("gallons: this.mode === CHARGE ? [V.gauche, V.droite] : R.gallons", "gallons: this.mode === CHARGE ? [V.gauche + INUTILISABLE, V.droite + INUTILISABLE] : R.gallons"),
 ("			this.v = {\n				pilote: personne(V.s1) ? V.s1 : PILOTE_DEFAUT, copilote: 0, passagers: p.passagers, massePassager: p.massePassager,",
  "			/* six personnes ou plus : l'avion n'a que cinq places de passager, le plan compte donc le pilote */\n			const compte = this.compte = p.passagers > PLACES_PASSAGERS && personne(p.massePassager);\n			this.v = {\n				pilote: compte ? p.massePassager : personne(V.s1) ? V.s1 : PILOTE_DEFAUT, copilote: 0, passagers: compte ? p.passagers - 1 : p.passagers, massePassager: p.massePassager,"),
 ("	const PERSONNE_MINI = 90;", "	const PLACES_PASSAGERS = 5;                       /* siege copilote et quatre sieges de cabine */\n	const PERSONNE_MINI = 90;"),
 ("		/* tout ce que le plan sait de cette phase */\n", "		/* fiche encore vide : le plan la remplit ; une saisie du pilote n'est jamais remplacee */\n		completer(plan) {\n			const F = this.ici;\n			if (!plan || F.piste.source || F.piste.attend || F.air.source || F.air.attend || F.avion.source !== \"sim\") { return; }\n			this.airPlan(plan); this.pistePlan(plan); this.avionPlan(plan);\n		}\n		/* tout ce que le plan sait de cette phase */\n"),
])
rempl("3c_perfs.js", [
 ('P.sens = i ? "atterrissage" : "decollage"; P.version++; this.maj(T.V, 0);', 'P.sens = i ? "atterrissage" : "decollage"; P.version++; P.completer(T.vol.plan); this.maj(T.V, 0);'),
])
rempl("3b_vol.js", [
 ("P.postes.concat(P.gallons).forEach((x, i) => {", "P.postes.concat(P.gallons.map(g => Math.max(0, g - INUTILISABLE))).forEach((x, i) => {"),
 ('			if (plan && C.mode !== CARBURANT && C.fret) {', '			if (plan && C.mode !== CARBURANT && C.compte) { A.push(["The plan counts " + p.passagers + " people: the pilot is one of them", "leg"]); }\n			if (plan && C.mode !== CARBURANT && C.fret) {'),
])
rempl("2b_simbrief.js", [
 ('const plein = utile / 2 + INUTILISABLE;\n			notes.push("Fuel: " + dec(nVolume(plein), 1) + " " + uniteVolume() + " in each tank, " + dec(nVolume(INUTILISABLE), 1) + " of it unusable");',
  'const plein = utile / 2 + INUTILISABLE;\n			notes.push("Fuel: " + dec(nVolume(utile / 2), 1) + " " + uniteVolume() + " usable in each tank, plus " + dec(nVolume(INUTILISABLE), 1) + " unusable");'),
])
rempl("2_calculs.js", [
 ("		if (V.uHuile > 1.05) {", "		const charge = !vol && V.masse > 2000 ? limites(chargement(V), true) : [];\n		if (charge.length) { aj(2, \"LOADING LIMIT\", charge[0]); }\n		if (V.uHuile > 1.05) {"),
])
rempl("4_instrument.js", [
 ('this.lecteur.poser(i ? "droite" : "gauche", g); }); }', 'this.lecteur.poser(i ? "droite" : "gauche", Math.max(0, g - INUTILISABLE)); }); }'),
])

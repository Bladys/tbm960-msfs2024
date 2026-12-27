# Retouches de 4_instrument.js : neuf pages, couche de chargement, clavier, actions differees, plan garde.
import pathlib, os
S = pathlib.Path(__file__).resolve().parent.parent / "ecran2" / "source"
def retouche(nom, liste):
    f = S / nom; t = f.read_text(encoding="utf-8")
    for avant, apres in liste:
        assert t.count(avant) == 1, (nom, t.count(avant), avant[:110])
        t = t.replace(avant, apres)
    n = f.with_name(nom + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(nom, len(t))
retouche("3b_vol.js", [('"s8", "lat", "lon", "capVrai", "altP", "air", "vent", "ventDe", "qnh", "separateur"];', '"s8"];')])
retouche("3c_perfs.js", [('boite(d, "pastille " + q[0], 18 + i * 206, 14, 16, 16); this["l" + i] = q[1]; return', 'boite(d, "pastille " + q[0], 18 + i * 206, 14, 16, 16); return')])
retouche("4_instrument.js", [
 ('		{ nom: "Engine", titre: "Engine and FADEC"', '		{ nom: "Flight", titre: "Flight plan", classe: PageVol, i: "M5 35a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M31 9a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M13 35H27A7 7 0 0 0 27 21H17A6 6 0 0 1 17 9H31" },\n		{ nom: "Engine", titre: "Engine and FADEC"'),
 ("			this.relie = false;\n		}\n		get templateID()", "			this.relie = false;\n			/* gardes quand les pages sont refaites */\n			this.vol = new Vol();\n			this.charge = new Charge();\n			this.differes = [];\n		}\n		get templateID()"),
 ("/[?&]page=([1-8])/i", "/[?&]page=([1-9])/i"),
 ("			this.V = this.lecteur.v;\n", "			this.V = this.lecteur.v;\n			this.perfs = new Fiches(this.V);\n"),
 ('const e = boite(m, "entree", 0, i * 114, 196, 114), s = dessin(e, 76, 18, 44, 44);', 'const e = boite(m, "entree", 0, i * 101, 196, 101), s = dessin(e, 76, 11, 44, 44);'),
 ('etiquette(e, "t24 c", 0, 68, 196, 32, p.nom);\n				boite(e, "marqueur", 0, 0, 8, 114);', 'etiquette(e, "t24 c", 0, 59, 196, 32, p.nom);\n				boite(e, "marqueur", 0, 0, 8, 101);'),
 ('			this.zone = boite(r, "zone", 220, 96, 1220, 864);\n', '			this.zone = boite(r, "zone", 220, 96, 1220, 864);\n			/* panneau de chargement, a la place de la page ; fait au premier usage */\n			this.couche = boite(r, "couche", 220, 96, 1220, 864);\n			this.coucheVue = new Vu(this.couche, false);\n			this.panneau = null;\n			this.panneauOuvert = false;\n'),
 ('			this.voile = boite(r, "voile", 196, 72, 1268, 912);\n', '			this.clavier = new Clavier(r);\n			this.voile = boite(r, "voile", 196, 72, 1268, 912);\n'),
 ('this.qTitre = new Texte(q, "t40 gras c", 20, 40, 856, 56);\n			this.qDetail = new Texte(q, "t28 c multi", 60, 116, 776, 80);', 'this.qTitre = new Texte(q, "t40 gras c", 20, 40, 856, 56);\n			this.qDetail = new Texte(q, "t28 c multi", 60, 116, 776, 80);'),
 ("			this.voileVu.mettre(false);\n			this.suite = null;\n			if (n !== this.page)", "			this.voileVu.mettre(false);\n			this.suite = null;\n			this.clavier.fermer();\n			this.panneauOuvert = false;\n			this.coucheVue.mettre(false);\n			if (n !== this.page)"),
 ("		/* ---- commandes de la tablette ---- */\n", """		/* reglages ouverts sur l'identifiant SimBrief */
		ouvrirTiers() { this.ouvrir(PAGE.reglages); this.pages[PAGE.reglages - 1].p.montrer(true); }

		/* ---- chargement : montrer, faire confirmer, ecrire, relire ---- */
		/* source : "plan" ou "avion" ; mode : CHARGE, CARBURANT ou TOUT */
		charger(source, mode) {
			const r = refusSol(this.V);
			if (r) { this.dire(r, "refus"); return; }
			if (source === "plan") { this.charge.depuisPlan(this.vol.plan, this.V, mode); } else { this.charge.depuisAvion(this.V, mode); }
			if (!this.panneau) { this.panneau = new PanneauCharge(this.couche, this); }
			this.pages[this.page - 1].vu.mettre(false);
			this.panneauOuvert = true;
			this.coucheVue.mettre(true);
			this.panneau.ouvrir();
		}
		fermerPanneau() { this.panneauOuvert = false; this.coucheVue.mettre(false); this.pages[this.page - 1].vu.mettre(true); this.pages[this.page - 1].p.maj(this.V, 0); }
		/* postes et gallons : valeurs a ecrire, ou null. fini(ecarts) une seconde apres, avec ce que le jeu a vraiment garde */
		ecrireCharge(postes, gallons, fini) {
			if (postes) { postes.forEach((w, i) => { ecrire("PAYLOAD STATION WEIGHT:" + (i + 1), "pounds", w); this.lecteur.poser("s" + (i + 1), w); }); }
			if (gallons) { gallons.forEach((g, i) => { ecrire("FUELSYSTEM TANK QUANTITY:" + (i + 1), "gallons", g); this.lecteur.poser(i ? "droite" : "gauche", g); }); }
			this.plusTard(1000, () => { ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "gauche", "droite", "masse"].forEach(c => this.lecteur.relire(c)); fini(ecartsCharge(this.V, postes, gallons)); });
		}
		/* a l'heure de la tablette, qui s'arrete avec elle */
		plusTard(ms, f) { this.differes.push({ t: this.horloge + ms, f: f }); }

		/* ---- commandes de la tablette ---- */
"""),
 ("			this.suivreTravail();\n			if (n % 2 === 0)", "			this.suivreTravail();\n			if (this.differes.length) { const prets = this.differes.filter(d => t >= d.t); this.differes = this.differes.filter(d => t < d.t); prets.forEach(d => d.f()); }\n			if (n % 10 === 0) { this.vol.restaurer(); }\n			if (n % 2 === 0)"),
 ("			this.pages[this.page - 1].p.maj(V, n);\n		}\n	}\n", "			if (this.panneauOuvert) { this.panneau.maj(V, n); } else { this.pages[this.page - 1].p.maj(V, n); }\n		}\n	}\n"),
 ("alarmes: alarmes, interpoler: interpoler\n", "alarmes: alarmes, interpoler: interpoler,\n		PAGE: PAGE, PISTES: PISTES, SAISIES: SAISIES, CHAMPS: CHAMPS, SimBrief: SimBrief, Terrains: Terrains, Vol: Vol, Charge: Charge, Fiches: Fiches, Memoire: Memoire, reduirePlan: reduirePlan, relirePlan: relirePlan, trierPlan: trierPlan,\n		autreAvion: autreAvion, agePlan: agePlan, masquer: masquer, ecartsCharge: ecartsCharge, utilisable: utilisable, lireMetar: lireMetar, ventPiste: ventPiste, altitudePression: altitudePression, calculPiste: calculPiste, cran: cran, couper: couper\n"),
])

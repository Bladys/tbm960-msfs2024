# -*- coding: utf-8 -*-
"""Corrections des constats des trois relecteurs, seconde partie : pages, saisie, panneau, instrument, couleurs.
A passer une seule fois, apres corrige_1.py. usage : corrige_2.py <dossier qui contient source/ et TBM960_Tablette.css>"""
import os, sys
R = sys.argv[1]; D = os.path.join(R, "source")
def rempl(nom, L, dossier=D):
    p = os.path.join(dossier, nom); s = open(p, encoding="utf-8", newline="").read(); assert "\r" not in s, nom
    for a, b in L:
        assert s.count(a) == 1, "%s : %d fois : %s" % (nom, s.count(a), a[:110]); s = s.replace(a, b)
    open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p); print("corrige", nom, len(L))

# ------------------------------------------------------------------ 2_calculs.js, 2d_vol.js : petits complements
rempl("2_calculs.js", [
 ("	/* demarrage, ventilation apres une interruption, ventilation manuelle : le demarreur entraine le moteur */\n",
  "	/* la meme raison en trois mots, a cote de boutons gris */\n	const motSol = V => V.sol < 0.5 ? \"Airplane in flight\" : V.vsol > 0.5 ? \"Airplane moving\" : \"\";\n	/* demarrage, ventilation apres une interruption, ventilation manuelle : le demarreur entraine le moteur */\n"),
])
rempl("2d_vol.js", [
 ("			this.moyenne = gens.length > 1 && Math.max.apply(null, gens) - Math.min.apply(null, gens) > 1; this.sansPilote = !(V.s1 > OCCUPE);\n",
  "			const moyenne = gens.length ? gens.reduce((a, b) => a + b, 0) / gens.length : PASSAGER_DEFAUT;\n			this.moyenne = gens.length > 1 && Math.max.apply(null, gens) - Math.min.apply(null, gens) > 1 ? moyenne : 0; this.sansPilote = !(V.s1 > OCCUPE);\n"),
 ("				massePassager: gens.length ? gens.reduce((a, b) => a + b, 0) / gens.length : PASSAGER_DEFAUT, bagages:", "				massePassager: moyenne, bagages:"),
 ("this.fret = p.fret || 0; this.moyenne = false;\n", "this.fret = p.fret || 0; this.moyenne = 0;\n"),
 ("this.plan = null; this.moyenne = false; this.sansPilote = false; }\n", "this.plan = null; this.moyenne = 0; this.sansPilote = false; }\n"),
 # P7 P8 P22 : textes d'aide et coupes, communs a deux pages
 ("	class Vol {\n", """	/* ce que le pilote peut faire apres une erreur de l'import ; les erreurs sont celles de DIT, dans 2b_simbrief.js */
	function aideImport(erreur) {
		return /Pilot ID/.test(erreur) ? "Check it in Settings, 3rd Party Programs." : /^No (connection|reply)/.test(erreur) ? "Check your internet connection, then try again."
			: /^Flight plan without|cannot be read/.test(erreur) ? "Generate the plan again on simbrief.com, then import it." : /canceled/.test(erreur) ? "Import it again when you are ready."
			: erreur && !/^No flight plan/.test(erreur) ? "Try again in a moment." : "Create your flight on simbrief.com, then import it here.";
	}
	/* texte coupe entre les mots, en morceaux de n signes au plus ; rien n'est perdu */
	function troncons(t, n) {
		const r = [];
		let l = "";
		t.split(" ").forEach(m => { if (l && l.length + 1 + m.length > n) { r.push(l); l = m; } else { l = l ? l + " " + m : m; } while (l.length > n) { r.push(l.slice(0, n)); l = l.slice(n); } });
		if (l || !r.length) { r.push(l); }
		return r;
	}

	class Vol {
"""),
])

# ------------------------------------------------------------------ 3a_saisie.js
rempl("3a_saisie.js", [
 ("() => { const a = this.o.autre; this.fermer(); a[1](); }", "() => { const a = this.o.autre; this.fermer(CHANGE); a[1](); }"),
 ("			this.ouvert = true;\n			this.montrer();\n", "			this.ouvert = true;\n			ecranChange();\n			this.montrer();\n"),
 ("		fermer() { this.ouvert = false;", "		fermer(duree) { if (this.ouvert) { ecranChange(duree || CHANGE_LONG); } this.ouvert = false;"),
 # C12 : la limite affichee par la page se tape
 ("b = Math.floor(d.max * k + 1e-6), u = d.unite()", "b = Math.round(d.max * k), u = d.unite()"),
])

# ------------------------------------------------------------------ 3_pages.js
rempl("3_pages.js", [
 ("tuile(0, \"Fuel\");", "tuile(0, \"Usable fuel\");"),
 ("carte(r, 776, 0, 444, 556, \"Active alerts\");", "carte(r, 776, 0, 444, 556, \"Alerts and messages\");"),
 ("ecartFort || Math.min(V.gauche, V.droite) < 9 ? \"ambre\" : \"blanc\");", "ecartFort || Math.min(V.gauche, V.droite) <= CARBURANT_BAS ? \"ambre\" : \"blanc\");"),
 # P23 : moteur arrete, la chronologie est celle du dernier demarrage
 ("			this.voie = new Texte(f, \"t26 gras d\", 380, 10, 346, 36);\n", "			this.voie = new Texte(f, \"t26 gras d\", 380, 10, 346, 36);\n			this.passe = new Texte(f, \"t24 leg g\", 20, 102, 300, 30);\n"),
 ("			const D = S.demarrage, e = etatFadec(V), tourne = D.actif;\n			if (tourne || n % 5 === 0) {\n				const faits = D.t.filter(x => x !== null).length;\n",
  "			/* moteur arrete : les temps sont ceux du dernier demarrage, en gris, et rien n'est allume */\n			const D = S.demarrage, e = etatFadec(V), tourne = D.actif, ancien = !tourne && V.feu < 0.5;\n			if (tourne || n % 5 === 0) {\n				const faits = ancien ? 0 : D.t.filter(x => x !== null).length;\n				this.passe.mettre(ancien && D.t[0] !== null ? \"Last start\" : \"\");\n"),
 ("					k.e.mettre(t !== null ? \"fait\" :", "					k.e.mettre(t !== null && !ancien ? \"fait\" :"),
 ("dec(t, 1) + \" s\", t !== null ? \"blanc\" :", "dec(t, 1) + \" s\", t !== null ? (ancien ? \"gris\" : \"blanc\") :"),
 # P3 P16 : page Weight
 ("			const c = carte(r, 0, 0, 560, 250, \"Fuel\");\n", "			const c = carte(r, 0, 0, 560, 250, \"Usable fuel\");\n"),
 ("			const s = carte(r, 0, 266, 560, 598, \"Payload\");\n			new Bouton(s, 296, 6, 244, 60, \"masse-repartir\", \"Smart loading\", () => T.charger(\"avion\", TOUT), \"\", \"t26\");\n",
  "			const s = carte(r, 0, 266, 560, 598, \"\");\n			/* titre, ou la raison pour laquelle rien ne se charge ; les boutons sont gris au meme moment */\n			this.chargeTitre = new Texte(s, \"t26 g\", 20, 10, 270, 36);\n			this.actions = [new Bouton(s, 296, 6, 244, 60, \"masse-repartir\", \"Smart loading\", () => T.charger(\"avion\", TOUT), \"\", \"t26\")];\n"),
 ("			const b = (x, y, l, nom, texte, f) => new Bouton(s, x, y, l, 68, \"masse-\" + nom, texte, f);\n", "			const b = (x, y, l, nom, texte, f) => { const q = new Bouton(s, x, y, l, 68, \"masse-\" + nom, texte, f); this.actions.push(q); return q; };\n"),
 # P12 : verdict sur deux lignes, chiffres hors limites en rouge
 ("""			this.verdict = new Texte(t, "t32 gras c verdict", 16, 14, 610, 52);
			const lig = (i, nom) => { const x = 20 + (i % 2) * 314, y = 76 + Math.floor(i / 2) * 50; etiquette(t, "t26 leg g", x, y, 180, 50, nom); return new Texte(t, "t28 gras d", x + 124, y, 168, 50); };
""", """			/* masses sur une ligne, centrages sur l'autre ; une seule phrase, en grand, quand elle suffit */
			const cadre = boite(t, "verdict", 16, 14, 610, 80);
			this.verdictEtat = new Etat(cadre);
			this.verdict = new Texte(cadre, "t32 gras c", 0, 0, 610, 80);
			this.verdicts = [0, 1].map(i => new Texte(cadre, "t26 gras c", 0, 4 + i * 36, 610, 36));
			const lig = (i, nom) => { const x = 20 + (i % 2) * 314, y = 100 + Math.floor(i / 2) * 45; etiquette(t, "t26 leg g", x, y, 180, 45, nom); return new Texte(t, "t28 gras d", x + 124, y, 168, 45); };
"""),
 ("			if (lb > p.max + 0.01) { this.T.dire(", "			if (lb > p.max + toleranceMasse()) { this.T.dire("),
 ("		/* pas de 10 lb ou de 5 kg, sur des valeurs rondes */\n", "		/* pas de 10 lb ou de 5 kg, sur des valeurs rondes ; 0,05 pas : 99,8 kg, le maximum de la soute arriere, est deja 100 kg, et l'appui suivant le dit */\n"),
 ("(sens > 0 ? (Math.floor(x / a + 0.001) + 1) * a : (Math.ceil(x / a - 0.001) - 1) * a) / u);", "(sens > 0 ? (Math.floor(x / a + 0.05) + 1) * a : (Math.ceil(x / a - 0.05) - 1) * a) / u);"),
 ("			this.adulte.mettre(this.choix < 6 ? \"1 adult\" : masse(this.type()), \"\");\n", "			this.adulte.mettre(this.choix < 6 ? \"1 adult\" : masse(this.type()));\n"),
 ("			const C = chargement(V), sol = V.sol > 0.5, L = limites(C, sol), ecartG = Math.abs(V.gauche - V.droite), a = autonomie(V);\n",
  "			const C = chargement(V), sol = V.sol > 0.5, E = ecartsLimites(C, sol), ecartG = Math.abs(V.gauche - V.droite), a = autonomie(V), refus = motSol(V);\n			this.chargeTitre.mettre(refus || \"Payload\", refus ? \"ambre\" : \"leg\");\n			this.actions.forEach(q => q.etat.mettre(refus ? \"gris\" : \"\"));\n"),
 ("				c.etat.mettre(q < 9 ? \"ambre\" : \"bleu\");\n", "				c.etat.mettre(q <= CARBURANT_BAS ? \"ambre\" : \"bleu\");\n"),
 ("""			this.pTotal.etat.mettre(L.length ? "hors" : "bon");
			this.verdict.mettre(L.length ? L[0] : "Within manual limits", L.length ? "rouge" : "vert");
			const q = this.lignes, marge = (sol ? MASSES.roulage : MASSES.decollage) - C.total;      /* meme limite que le verdict */
			q[0].mettre(masse(VIDE.masse), "blanc"); q[1].mettre(masse(C.total), C.total > (sol ? MASSES.roulage : MASSES.decollage) ? "ambre" : "blanc");
			q[2].mettre(masse(C.charge), "blanc"); q[3].mettre(dec(C.cg, 1) + "%", "blanc");
			q[4].mettre(masse(C.carburant), "blanc"); q[5].mettre(masse(marge), marge < 0 ? "ambre" : "blanc");
			q[6].mettre(masse(C.sans), C.sans > MASSES.sansCarburant ? "ambre" : "blanc"); q[7].mettre(dec(C.cgSans, 1) + "%", "blanc");
""", """			const lourd = E.total ? "Overweight by " + masseHaut(E.total) + (E.sans ? ", MZFW by " + masseHaut(E.sans) : "") : E.sans ? "Over max zero fuel weight by " + masseHaut(E.sans) : "";
			const centre = E.cg ? E.cg + (E.cgSans ? E.cgSans.replace("Zero fuel C.G.", ", zero fuel") : "") : E.cgSans, deuxLignes = lourd && centre, hors = lourd || centre;
			this.pTotal.etat.mettre(hors ? "hors" : "bon");
			this.verdictEtat.mettre(hors ? "rouge" : "vert");
			this.verdict.mettre(deuxLignes ? "" : hors || "Within manual limits", hors ? "blanc" : "vert");
			this.verdicts[0].mettre(deuxLignes ? lourd : "", "blanc"); this.verdicts[1].mettre(deuxLignes ? centre : "", "blanc");
			const q = this.lignes, marge = (sol ? MASSES.roulage : MASSES.decollage) - C.total, ton = x => x ? "rouge" : "blanc";      /* meme limite que le verdict */
			q[0].mettre(masse(VIDE.masse), "blanc"); q[1].mettre(masse(C.total), ton(E.total));
			q[2].mettre(masse(C.charge), "blanc"); q[3].mettre(dec(C.cg, 1) + "%", ton(E.cg));
			q[4].mettre(masse(C.carburant), "blanc"); q[5].mettre(E.total ? "-" + masseHaut(E.total) : masse(Math.max(0, marge)), ton(E.total));
			q[6].mettre(masse(C.sans), ton(E.sans)); q[7].mettre(dec(C.cgSans, 1) + "%", ton(E.cgSans));
"""),
 # P16 : page Service
 ("			const c = carte(r, 0, 0, 760, 864, \"Component wear\");\n", "			const c = carte(r, 0, 0, 760, 864, \"Component wear\");\n			this.refus = new Texte(c, \"t26 d\", 330, 10, 412, 36);      /* pourquoi les boutons sont gris */\n"),
 ("			const gros = (y, nom, texte, n, titre, detail) => new Bouton(z, 16, y, 410, 64, \"entretien-\" + nom, texte, () => T.confirmer(titre, detail, () => T.demander(n)));\n			gros(14, ",
  "			/* le refus vient avant la question : inutile de faire confirmer ce qui sera refuse */\n			const gros = (y, nom, texte, n, titre, detail) => new Bouton(z, 16, y, 410, 64, \"entretien-\" + nom, texte, () => { const refus = T.refusTravail(); if (refus) { T.dire(refus, \"refus\"); return; } T.confirmer(titre, detail, () => T.demander(n)); });\n			this.gros = [gros(14, "),
 ("\"Recorded values will be lost.\\nDo this after the engine inspection.\");\n			gros(86,", "\"Recorded values will be lost.\\nDo this after the engine inspection.\"),\n			gros(86,"),
 ("\"All components return to new condition.\\nHours and cycles are kept.\");\n			gros(158,", "\"All components return to new condition.\\nHours and cycles are kept.\"),\n			gros(158,"),
 ("\"Components, hours, cycles and exceedances\\nall restart from zero.\");\n", "\"Components, hours, cycles and exceedances\\nall restart from zero.\")];\n"),
 ("			const attend = this.T.travail > 0, L = [];\n", "			const attend = this.T.travail > 0, refus = this.T.refusTravail(), L = [];\n			this.refus.mettre(attend ? \"\" : motSol(V) || (refus ? (V.feu > 0.5 ? \"Engine running\" : \"Starter engaged\") : \"\"), \"ambre\");\n			this.gros.forEach(b => b.etat.mettre(refus ? \"gris\" : \"\"));\n"),
 ("attend ? \"choisi\" : u >= USURE_PREVOIR ? \"appel\" : \"\");", "attend ? \"choisi\" : refus ? \"gris\" : u >= USURE_PREVOIR ? \"appel\" : \"\");"),
 ("dec(V.vibHz, 1) + \" Hz\" : \"- -\", \"blanc\");", "dec(V.vibHz, 1) + \" Hz\" : \"-\", \"blanc\");"),
])

# ------------------------------------------------------------------ 3b_vol.js
rempl("3b_vol.js", [
 ("	const LIGNES_ROUTE = 12;\n", "	const LIGNES_ROUTE = 12;\n	const SIGNES_ROUTE = 120;                          /* route : ce qui tient sur deux lignes */\n	const MASSE_LIBRE = CENTRAGE_AVANT[CENTRAGE_AVANT.length - 2][0];      /* 7394 lb : au-dessus, la masse admise au decollage depend du centrage [O 2.5] */\n"),
 # P20
 ("[\"Summary\", \"Nav log\", \"Weather\"], i => { T.vol.onglet = i; this.maj(T.V, 0); });", "[\"Summary\", \"Nav log\", \"Weather\"], i => { if (!T.vol.plan) { T.dire(\"Import a flight plan first.\", \"refus\"); return; } T.vol.onglet = i; this.maj(T.V, 0); });"),
 # J2 : le grand bouton n'est plus sous les boutons de la question
 ("			this.videTitre = new Texte(v, \"t40 gras c\", 20, 220, 1176, 56);\n			this.videTexte = new Texte(v, \"t28 leg c multi\", 110, 296, 996, 90);\n			this.grand = new Bouton(v, 418, 420, 380, 84,",
  "			this.videTitre = new Texte(v, \"t40 gras c\", 20, 270, 1176, 56);\n			this.videTexte = new Texte(v, \"t28 leg c multi\", 110, 346, 996, 90);\n			/* plus bas que les boutons d'une question (y 570 a 648 de l'ecran) : un double appui sur Confirm ne lance rien */\n			this.grand = new Bouton(v, 418, 500, 380, 84,"),
 # P22 : route entiere
 ("			this.route = new Texte(q, \"t24 g libre\", 20, 10, 1176, 72);\n", "			this.route = new Texte(q, \"t24 g libre\", 20, 10, 1030, 72);\n			this.routeVu = new Vu(new Bouton(q, 1066, 14, 136, 60, \"vol-route-suite\", \"More\", () => { T.vol.troncon++; T.vol.version++; this.maj(T.V, 0); }, \"\", \"t26\").e, false);\n"),
 ("			const c = carte(s, 824, 422, 396, 282, \"Payload\");\n", "			const c = carte(s, 824, 422, 396, 282, \"Payload\");\n			this.chargeRefus = new Texte(c, \"t24 d\", 130, 10, 244, 36);\n"),
 ("			b(0, 200, \"charge\", \"Load payload\", () => T.charger(\"plan\", CHARGE));\n			b(210, 170, \"carburant\", \"Load fuel\", () => T.charger(\"plan\", CARBURANT));\n			b(390, 170, \"tout\", \"Load all\", () => T.charger(\"plan\", TOUT));\n",
  "			this.chargeurs = [b(0, 200, \"charge\", \"Load payload\", () => T.charger(\"plan\", CHARGE)), b(210, 170, \"carburant\", \"Load fuel\", () => T.charger(\"plan\", CARBURANT)), b(390, 170, \"tout\", \"Load all\", () => T.charger(\"plan\", TOUT))];\n"),
 ("[\"Wind\", 800, 180, \"d\"]", "[\"Wind, true\", 800, 180, \"d\"]"),
 ("maintenant = Date.now() / 1000, cle = [F.version, F.occupe, id, F.onglet, F.debut, F.station, Math.floor(maintenant / 60)].join(\"/\");", "maintenant = Date.now() / 1000, refus = motSol(V), cle = [F.version, F.occupe, id, F.onglet, F.debut, F.station, Math.floor(maintenant / 60), refus].join(\"/\");"),
 ("			this.couches.forEach((c, i) => c.mettre(!!p && i === F.onglet));\n", "			this.couches.forEach((c, i) => c.mettre(!!p && i === F.onglet));\n			this.chargeurs.forEach(b => b.etat.mettre(refus ? \"gris\" : \"\"));\n			this.chargeRefus.mettre(!refus ? \"\" : V.sol < 0.5 ? \"no loading in flight\" : \"no loading: moving\", \"ambre\");\n"),
 # P6 P8
 ("\"This takes up to 20 seconds.\" : !id ? \"Enter your SimBrief ID once:\\nSettings, 3rd Party Programs, SimBrief ID.\" : /Pilot ID/.test(F.erreur) ? \"Check it in Settings, 3rd Party Programs.\" : /^No (connection|reply)/.test(F.erreur) ? \"Check your internet connection, then try again.\" : \"Create your flight on simbrief.com, then import it here.\");",
  "\"This takes up to 25 seconds.\" : !id ? \"Enter your SimBrief ID once:\\nSettings, 3rd Party Programs, SimBrief ID.\" : aideImport(F.erreur));"),
 ("			this.route.mettre(\"Route  \" + couper(p.route || \"none in this plan\", 160));\n", "			const R = troncons(p.route || \"none in this plan\", SIGNES_ROUTE), k = this.T.vol.troncon % R.length;\n			this.route.mettre(\"Route\" + (R.length > 1 ? \" \" + (k + 1) + \" of \" + R.length : \"\") + \"  \" + R[k]);\n			this.routeVu.mettre(R.length > 1);\n"),
 # C5 : la limite au decollage depend du centrage
 ("				const l = this.masses[i], reste = q[0] === null ? null : q[1] - q[0], trop = reste !== null && reste < -0.5;\n				l[0].mettre(masseOu(q[0]), trop ? \"rouge\" : \"blanc\");\n				l[1].mettre(masse(q[1]));\n				l[2].mettre(reste === null ? RIEN : trop ? masse(-reste) + \" over\" : masse(reste), trop ? \"rouge\" : \"vert\");\n",
  """				const l = this.masses[i], reste = q[0] === null ? null : q[1] - q[0], trop = reste !== null && reste < -0.5, selon = i === 1 && !trop && q[0] > MASSE_LIBRE + 0.5;
				l[0].mettre(masseOu(q[0]), trop ? "rouge" : "blanc");
				/* entre 7394 et 7615 lb, la masse admise depend du centrage : le panneau de chargement le calcule */
				l[1].mettre(selon ? milliers(nMasse(MASSE_LIBRE)) + " to " + milliers(nMasse(q[1])) : masse(q[1]), selon ? "ambre" : "leg");
				l[2].mettre(reste === null ? RIEN : trop ? masseHaut(-reste) + " over" : selon ? "check C.G." : masse(reste), reste === null ? "gris" : trop ? "rouge" : selon ? "ambre" : "vert");
"""),
 # P18 : le detail fait la somme du bloc
 ("			const d = [[\"taxi\", g.roulage], [\"trip\", g.etape], [\"alternate\", g.degagement], [\"reserve\", g.reserve]].filter(q => q[1] !== null).map(q => q[0] + \" \" + milliers(nMasse(q[1])));\n			this.detail.mettre(d.length ? \"Fuel: \" + d.join(\", \") + \" \" + uniteMasse() : \"\");\n",
  """			/* toutes les parts du bloc ; "other" : ce que le plan compte sans le nommer, pour que la somme tombe juste */
			const d = [["taxi", g.roulage], ["trip", g.etape], ["cont", g.imprevu], ["altn", g.degagement], ["reserve", g.reserve], ["extra", g.extra]].filter(q => q[1] >= 0.5), autre = d.length && g.bloc !== null ? d.reduce((x, q) => x - q[1], g.bloc) : 0;
			if (autre >= 1) { d.push(["other", autre]); }
			const t = d.map(q => q[0] + " " + milliers(nMasse(q[1]))).join(", ");
			this.detail.mettre(t ? t.charAt(0).toUpperCase() + t.slice(1) + " " + uniteMasse() : "");
"""),
 # P11 : un champ gris le dit
 ("			this.s = {};\n			Object.keys(SAISIES).forEach((cle, i) => { this.s[cle] = new Saisie(c, 10, 46 + i * 65, 352, 61, \"charge-\" + cle, SAISIES[cle].nom, s => { T.charge.pas(cle, s); this.ecarts = []; this.maj(T.V, 0); }, () => saisirNombre(T, SAISIES[cle], T.charge.v[cle], x => { T.charge.v[cle] = x; this.ecarts = []; this.maj(T.V, 0); })); });\n",
  """			this.s = {};
			/* un champ gris ne sera pas ecrit : il le dit, au lieu de changer sans effet */
			const permis = cle => { if (this.actif(cle)) { return true; } T.dire(cle === "gallons" ? "Fuel is kept: choose Fuel to change it." : "Payload is kept: choose Payload to change it.", "refus"); return false; };
			Object.keys(SAISIES).forEach((cle, i) => {
				this.s[cle] = new Saisie(c, 10, 46 + i * 65, 352, 61, "charge-" + cle, SAISIES[cle].nom, s => { if (!permis(cle)) { return; } T.charge.pas(cle, s); this.ecarts = []; this.maj(T.V, 0); },
					() => { if (!permis(cle)) { return; } saisirNombre(T, SAISIES[cle], T.charge.v[cle], x => { T.charge.v[cle] = x; this.ecarts = []; this.maj(T.V, 0); }); });
			});
"""),
 # J2 : Cancel n'est plus au-dessus des boutons qui vident un siege, sur la page Weight
 ("			this.bAnnuler = new Bouton(r, 0, 792, 300, 72, \"charge-annuler\", \"Cancel\", () => T.fermerPanneau());\n			this.etat = new Texte(r, \"t28 gras c\", 310, 792, 500, 72);\n",
  "			/* a droite de x = 576 : la page Weight, dessous, n'y a aucun bouton ; un double appui sur Cancel ne vide pas un siege */\n			this.etat = new Texte(r, \"t28 gras c\", 0, 792, 574, 72);\n			this.bAnnuler = new Bouton(r, 584, 792, 226, 72, \"charge-annuler\", \"Cancel\", () => T.fermerPanneau());\n"),
 ("		confirmer() {\n			const T = this.T, C = T.charge, r = refusSol(T.V);\n			if (this.verifie) { return; }\n			if (r) { T.dire(r, \"refus\"); return; }\n",
  """		actif(cle) { const m = this.T.charge.mode; return cle === "etape" || (cle === "gallons" ? m !== CHARGE : m !== CARBURANT); }
		/* accord : le pilote a deja dit oui a la question */
		confirmer(accord) {
			const T = this.T, C = T.charge, r = refusSol(T.V) || C.manque();
			if (this.verifie) { return; }
			if (r) { T.dire(r, "refus"); return; }
			if (moteurTourne(T.V) && accord !== true) { T.confirmer("Engine running: load anyway?", "The propeller is turning.\\nShut the engine down first if you can.", () => this.confirmer(true)); return; }
"""),
 ("refus = refusSol(V), tourne = moteurTourne(V);\n			const cle = [C.source,", "refus = refusSol(V), tourne = moteurTourne(V), manque = C.manque(), ecartG = C.mode === CHARGE ? Math.abs(V.gauche - V.droite) : 0;      /* le carburant deja a bord reste comme il est */\n			const cle = [C.source,"),
 ("				const d = SAISIES[k], u = d.unite(), actif = k === \"etape\" || (k === \"gallons\" ? C.mode !== CHARGE : C.mode !== CARBURANT);\n", "				const d = SAISIES[k], u = d.unite(), actif = this.actif(k);\n"),
 # C6 C7
 ("			let depasse = false;\n			[R.roulage,", "			/* hors : le centrage peut sortir du domaine en vol seulement, entre deux des quatre lignes */\n			let depasse = R.hors || ecartG > ECART_MAX;\n			[R.roulage,"),
 ("			if (tourne) { A.push([\"Engine running: shut it down before loading.\", \"ambre\"]); }\n			R.alertes.forEach(t => A.push([t, \"ambre\"]));\n			if (!R.alertes.length) { A.push([\"Within all manual limits.\", \"vert\"]); }\n",
  """			if (manque) { A.push([manque, "ambre"]); }
			if (tourne) { A.push(["Engine running: loading not recommended", "ambre"]); }
			if (ecartG > ECART_MAX) { A.push(["Fuel imbalance: " + volume(ecartG) + " between tanks, " + volume(ECART_MAX) + " at most", "ambre"]); }
			R.alertes.forEach(t => A.push([t, "ambre"]));
			if (!R.alertes.length && !depasse && !manque) { A.push(["Within all manual limits.", "vert"]); }
"""),
 # C4 P21
 ("			if (plan && C.mode !== CARBURANT && C.fret) { A.push(", "			if (C.sansPilote && C.mode !== CARBURANT && v.pilote === PILOTE_DEFAUT) { A.push([\"Pilot seat empty now: \" + masse(PILOTE_DEFAUT) + \" proposed\", \"leg\"]); }\n			if (C.moyenne && C.mode !== CARBURANT && v.massePassager === C.moyenne) { A.push([\"Seat weights differ: average used, same total\", \"leg\"]); }\n			if (plan && C.mode !== CARBURANT && C.fret && v.bagages === C.bagagesPlan) { A.push("),
 ("this.verifie ? \"Checking...\" : depasse ? \"Outside manual limits\" : \"\",", "this.verifie ? \"Checking...\" : manque ? \"Values missing\" : depasse ? \"Outside manual limits\" : \"\","),
 ("			this.bConfirmer.etat.mettre(refus || this.verifie ? \"gris\" : \"\");\n", "			this.bConfirmer.etat.mettre(refus || manque || this.verifie ? \"gris\" : \"\");\n"),
])

# ------------------------------------------------------------------ 3c_perfs.js
rempl("3c_perfs.js", [
 ("	const PISTES_PAR_ECRAN = 14;\n", "	const PISTES_PAR_ECRAN = 14;\n	const ECART_PLAN = 50;                             /* lb [E] : au-dela, l'avion n'est plus charge comme le plan */\n	const HPA_PAR_POUCE = 33.863886;                   /* hectopascals par pouce de mercure */\n"),
 # J4 : pas de liste pendant un chargement
 ("() => { if (!P.ici.piste.terrain) { T.dire(\"Choose an airport first.\", \"refus\"); return; } this.debut = 0; this.ouvrirListe(true); });", "() => {\n				const q = P.ici.piste;\n				if (q.attend) { T.dire(\"Airport loading: wait a moment.\", \"attente\"); return; }\n				if (!q.terrain) { T.dire(\"Choose an airport first.\", \"refus\"); return; }\n				this.debut = 0; this.ouvrirListe(true);\n			});"),
 ("bloc(2, \"Aircraft\", \"avion\",", "bloc(2, \"Airplane\", \"avion\","),
 ("			this.montee = [[\"Climb speed\", 0], [\"Rate of climb\", 1], [\"Time per 1,000 ft\", 2]].map(q => { etiquette(v2.c, \"t24 leg g\", 16, 284 + q[1] * 40, 200, 40, q[0]); return new Texte(v2.c, \"t26 gras d\", 190, 284 + q[1] * 40, 190, 40); });\n",
  "			/* montee initiale au decollage, remise des gaz a l'atterrissage : la premiere ligne le dit */\n			this.monteeNom = new Texte(v2.c, \"t24 leg g\", 16, 284, 200, 40);\n			this.montee = [\"\", \"Rate of climb\", \"Time per 1,000 ft\"].map((t, i) => { if (t) { etiquette(v2.c, \"t24 leg g\", 16, 284 + i * 40, 200, 40, t); } return new Texte(v2.c, \"t26 gras d\", 190, 284 + i * 40, 190, 40); });\n"),
 # J4 : la piste choisie est celle qui est ecrite sur le bouton
 ("() => { const t = P.ici.piste.terrain, q = t && t.pistes[this.debut + i]; if (q) { P.choisirPiste(q); this.ouvrirListe(false); } });", "() => {\n					/* la piste ecrite sur ce bouton, pas celle qui a pris son rang ; si le terrain a change, la liste se ferme */\n					const q = this.choix[i].p;\n					if (q && P.ici.piste.terrain === this.terrainListe) { P.choisirPiste(q); }\n					this.ouvrirListe(false);\n				});"),
 ("				this.choix.push({ vu: new Vu(b.e, false), etat: b.etat,", "				this.choix.push({ p: null, vu: new Vu(b.e, false), etat: b.etat,"),
 ("\"More\", () => { const n = P.ici.piste.terrain.pistes.length; this.debut =", "\"More\", () => { const t = P.ici.piste.terrain; if (!t || t !== this.terrainListe) { this.ouvrirListe(false); return; } const n = t.pistes.length; this.debut ="),
 # C13
 ("				plus.point = true; plus.longueur = 5; plus.aide = \"850 to 1,085 hPa, or 25.00 to 32.00 inHg\";\n				plus.valider = t => { const x = Number(t), h = x >= 25 && x <= 32.05 ? x * 33.863886 : x; if (!(h >= d.min && h <= d.max)) { return \"Outside 850 to 1,085 hPa or 25.00 to 32.00 inHg\"; } fini(h); return \"\"; };\n",
  """				const bas = Math.ceil(d.min / HPA_PAR_POUCE * 100 - 1e-6) / 100, haut = Math.floor(d.max / HPA_PAR_POUCE * 100 + 1e-6) / 100, plage = milliers(d.min) + " to " + milliers(d.max) + " hPa, or " + bas.toFixed(2) + " to " + haut.toFixed(2) + " inHg";
				plus.point = true; plus.longueur = 5; plus.aide = plage;
				plus.valider = t => { const x = Number(t), h = x < 100 ? x * HPA_PAR_POUCE : x; if (!(h >= d.min && h <= d.max)) { return "Outside " + plage; } fini(h); return ""; };
"""),
 ("		ouvrirListe(oui) { this.listeOuverte = oui;", "		ouvrirListe(oui) { if (oui !== this.listeOuverte) { ecranChange(); } this.listeOuverte = oui;"),
 ("			const P = this.T.perfs, F = P.ici, t = F.piste.terrain, a = F.air;\n			this.listeTitre", "			const P = this.T.perfs, F = P.ici, t = this.terrainListe = F.piste.terrain, a = F.air;\n			this.listeTitre"),
 ("				const p = t.pistes[this.debut + i];\n				c.vu.mettre(!!p);\n", "				const p = c.p = t.pistes[this.debut + i] || null;\n				c.vu.mettre(!!p);\n"),
 ("			if (n % 2 || this.listeOuverte) { return; }\n			const P = this.T.perfs, F = P.ici, b = F.piste, a = F.air, v = F.avion;\n			/* recalcul seulement si une donnee a change de facon visible : l'avion, suivi en direct, est arrondi */\n			const m = P.avion(F), cle = [P.version, P.sens, Math.round(m.masse / 5), m.separateur, U.code, !!this.T.vol.plan].join(\"/\");\n",
  """			if (n % 2) { return; }
			const P = this.T.perfs, F = P.ici, b = F.piste, a = F.air, v = F.avion, plan = this.T.vol.plan, sol = V.sol > 0.5, maintenant = Date.now() / 1000;
			/* le terrain a change sous la liste : ses pistes ne sont plus celles de la fiche */
			if (this.listeOuverte) { if (b.terrain !== this.terrainListe) { this.ouvrirListe(false); } return; }
			/* recalcul seulement si une donnee a change de facon visible : l'avion, suivi en direct, est arrondi, et l'age du plan compte en heures */
			const m = P.avion(F), cle = [P.version, P.sens, Math.round(m.masse / 5), Math.round(V.masse / 20), sol, m.separateur, U.code, !!plan, Math.floor(maintenant / 3600)].join("/");
"""),
 # C1
 ("			const altitudeSeule = a.directe && !connu(a.qnh) || a.directe && a.source === \"main\", pa =", "			const directe = P.directe(F), altitudeSeule = directe && (!connu(a.qnh) || a.source === \"main\"), pa ="),
 ("			this.sMasse.v.mettre(masse(X.masse), \"blanc\");\n", "			this.sMasse.v.mettre(masse(X.masse), X.rampe ? \"ambre\" : \"blanc\");\n"),
 # P4 : apres l'approche, c'est la remise des gaz qui compte
 ("""			/* montee [O 5.10.1] : meme masse, meme altitude, meme temperature */
			const mt = X.alt !== null && connu(a.temp) ? performances({ masse: X.masse, alt: X.alt, temp: a.temp, vent: 0, piste: 0, separateur: X.separateur }).montee : null, vz = mt && !mt.refus ? mt.vz : null;
			this.montee[0].mettre("124 KIAS", "blanc");
""", """			/* montee initiale [O 5.10.1] ou remise des gaz, train sorti et volets LDG [O 5.10.10] : meme masse, meme altitude, meme temperature */
			const pf = X.alt !== null && connu(a.temp) ? performances({ masse: X.calcul, alt: X.alt, temp: a.temp, vent: 0, piste: 0, separateur: X.separateur }) : null, mt = pf && (decolle ? pf.montee : pf.remise), vz = mt && !mt.refus ? mt.vz : null;
			this.monteeNom.mettre(decolle ? "Climb speed" : "Go-around speed");
			this.montee[0].mettre(decolle ? "124 KIAS" : vz === null ? RIEN : mt.ias + " KIAS", "blanc");
"""),
 # C2 C15 P13 : rouge pour ce qui interdit, ambre pour une reserve
 ("			/* bandeau : une phrase, qui nomme la limite */\n			const manque = X.manque.concat(connu(b.longueur) || !bon ? [] : [\"runway length\"]), reste = bon ? R.limites.slice() : [];\n",
  "			/* bandeau : une phrase, qui nomme la limite. Rouge : interdit ou trop court. Ambre : marge faible, ou piste assez longue avec une reserve, ecrite a cote */\n			const manque = X.manque.concat(connu(b.longueur) || !bon ? [] : [\"runway length\"]), A = bon ? R.limites.map((t, i) => [t, i < R.graves ? \"rouge\" : \"ambre\"]).filter(q => !/^Margin /.test(q[0])) : [];\n"),
 ("""			if (X.manque.length || (bon && R.etat === "")) { mot = "Missing: " + manque.join(", "); ton = "leg"; }
			else if (R.refus) { mot = R.refus; ton = "rouge"; }
			else if (R.etat === "bon") { mot = "Runway OK, margin " + milliers(marge) + " " + uniteLongueur() + " (+" + pourcent + "%)"; ton = "vert"; }
			else if (R.etat === "juste") { reste.length = 0; mot = "Short margin: " + milliers(marge) + " " + uniteLongueur() + " (+" + pourcent + "%), below 15%"; ton = "ambre"; }
			else { mot = reste.shift(); ton = "rouge"; if (juge === "court") { mot = "Runway too short by " + milliers(-marge) + " " + uniteLongueur(); } }
""", """			if (X.manque.length || (bon && R.etat === "")) { mot = "Missing: " + manque.join(", "); ton = "leg"; }
			else if (R.refus) { mot = R.refus; ton = "rouge"; }
			else if (R.etat === "non") { mot = A.shift()[0]; ton = "rouge"; if (juge === "court") { mot = "Runway too short by " + milliers(-marge) + " " + uniteLongueur(); } }
			else if (juge === "juste") { mot = "Short margin: " + milliers(marge) + " " + uniteLongueur() + " (+" + pourcent + "%), below 15%"; ton = "ambre"; }
			else { mot = "Runway OK, margin " + milliers(marge) + " " + uniteLongueur() + " (+" + pourcent + "%)"; ton = R.etat === "bon" ? "vert" : "ambre"; }
"""),
 # C8 C14 P5 P9 P14 : remarques, celles qui demandent une decision d'abord
 ("""			/* ce que le calcul ne compte pas, ou compte au plus prudent */
			const N = reste.map(t => [t, "rouge"]);
			if (bon && R.etat === "juste") { N.push(["The 15% margin is not in the manual: your call", "leg"]); }
			if (X.manque.length && b.icao && !b.terrain) { N.push(["Enter the runway length, heading and elevation", "leg"]); }
			if (bon) { R.notes.forEach(t => N.push([t, "leg"])); }
			if (a.source !== "main" && a.icao && b.icao && a.icao !== b.icao) { N.unshift(["Weather is for " + a.icao + ", runway at " + b.icao, "ambre"]); }
			if (a.rafales && !a.composantes) { N.push(["Gusts are not counted: no figure in the manual", "ambre"]); }
			if (variable) { N.push(["Variable wind: counted as full tailwind", "leg"]); }
			else if (!a.composantes && a.vent > 0 && !connu(a.de)) { N.push(["No wind direction: counted as full tailwind", "ambre"]); }
			if (a.composantes && connu(a.axe) && !connu(a.travers)) { N.push(["Crosswind not entered: not checked", "ambre"]); }
			if (b.etat !== null""", """			/* ce qui demande une decision (A), puis ce que le calcul ne compte pas, ou compte au plus prudent (G) */
			const G = [];
			if (a.source !== "main" && a.icao && b.icao && a.icao !== b.icao) { A.push(["Weather is for " + a.icao + ", runway at " + b.icao, "ambre"]); }
			if (X.rampe) { A.push(["Ramp weight: burn " + masseHaut(X.rampe) + " before takeoff", "ambre"]); }
			if (decolle && v.source === "plan" && plan && sol && V.masse > 2000 && Math.abs(V.masse - v.masse - (plan.carburant.roulage || 0)) > ECART_PLAN) { A.push(["Airplane now " + masse(V.masse) + ": tap Simulator", "ambre"]); }
			if (a.source === "plan" && plan) { const age = agePlan(plan.date, maintenant); if (!connu(plan.date) || age[1] === "ambre") { A.push(["Weather from a plan " + (connu(plan.date) ? age[0] : "without a date"), "ambre"]); } }
			if (a.rafales && !a.composantes) { A.push(["Gusts are not counted: no figure in the manual", "ambre"]); }
			if (!variable && !a.composantes && a.vent > 0 && !connu(a.de)) { A.push(["No wind direction: counted as full tailwind", "ambre"]); }
			if (a.composantes && connu(a.axe) && !connu(a.travers)) { A.push(["Crosswind not entered: not checked", "ambre"]); }
			if (juge === "juste") { G.push(["The 15% margin is not in the manual: your call", "leg"]); }
			if (X.manque.length && b.icao && !b.terrain) { G.push(["Enter the runway length, heading and elevation", "leg"]); }
			if (!decolle && v.source === "sim" && sol) { G.push(["Current weight: trip fuel not deducted", "leg"]); }
			if (variable) { G.push(["Variable wind: counted as full tailwind", "leg"]); }
			if (bon) { R.notes.forEach(t => G.push([t, "leg"])); } else if (vz !== null && mt.garde.length) { G.push([(decolle ? "Climb" : "Go-around") + ": figures for " + mt.garde.join(", "), "leg"]); }
			const N = A.concat(G);
			if (b.etat !== null"""),
 ("w.travers > 20.05 ? \"rouge\" : \"blanc\"],", "w.travers > 20.05 ? \"ambre\" : \"blanc\"],"),
 ("\"Manual tables 5.14 and 5.10.1: flaps LDG,", "\"Manual tables 5.14 and 5.10.10: flaps LDG,"),
])

# ------------------------------------------------------------------ 3d_reglages.js
rempl("3d_reglages.js", [
 ("\"Show\", () => { this.clair = !this.clair; this.peindre(); });", "\"Show\", () => { if (!(T.V.simbrief > 0) && !this.texte) { T.dire(\"No SimBrief ID to show.\", \"refus\"); return; } this.clair = !this.clair; this.peindre(); });"),
 # P7 : la cause en entier, puis quoi faire
 (" : [[couper(r.erreur, 40), \"ambre\"], [/Pilot ID/.test(r.erreur) ? \"Check the digits, then save them again.\" : \"\", \"blanc\"]];",
  "\n					: troncons(r.erreur, 36).map(t => [t, \"ambre\"]).concat(troncons(/Pilot ID/.test(r.erreur) ? \"Check the digits, then save them again.\" : aideImport(r.erreur), 42).map(t => [t, \"blanc\"]));"),
])

# ------------------------------------------------------------------ 4_instrument.js
rempl("4_instrument.js", [
 ("			n = borner(Math.round(n) || 1, 1, PAGES.length);\n", "			n = borner(Math.round(n) || 1, 1, PAGES.length);\n			ecranChange();\n			/* un message de la page d'avant ne suit pas, sauf s'il vient d'etre dit avec ce changement de page */\n			if (n !== this.page && this.messageDebut !== this.horloge) { this.messageFin = 0; this.messageVu.mettre(false); }\n"),
 ("			this.pages[this.page - 1].vu.mettre(false);\n			this.panneauOuvert = true;\n", "			ecranChange(CHANGE_LONG);\n			this.pages[this.page - 1].vu.mettre(false);\n			this.panneauOuvert = true;\n"),
 ("		fermerPanneau() { this.panneauOuvert = false;", "		fermerPanneau() { ecranChange(CHANGE_LONG); this.panneauOuvert = false;"),
 ("		allumer(oui) { this.ecrireTab(", "		allumer(oui) { ecranChange(CHANGE_LONG); this.ecrireTab("),
 # P16
 ("""		demander(n) {
			const V = this.V, r = refusSol(V) || (V.feu > 0.5 ? "Engine running: shut it down first." : demarreur(V) ? "Starter engaged: wait for it to stop." : "");
			if (this.travail) { this.dire("A job is already in progress.", "refus"); return; }
			if (r) { this.dire(r, "refus"); return; }
""", """		/* "" si un travail peut commencer */
		refusTravail() { const V = this.V; return this.travail ? "A job is already in progress." : refusSol(V) || (V.feu > 0.5 ? "Engine running: shut it down first." : demarreur(V) ? "Starter engaged: wait for it to stop." : ""); }
		demander(n) {
			const r = this.refusTravail();
			if (r) { this.dire(r, "refus"); return; }
"""),
 ("			this.messageFin = this.horloge + REGLAGES.messageDuree;\n", "			this.messageDebut = this.horloge;\n			this.messageFin = this.horloge + REGLAGES.messageDuree;\n"),
 ("this.suite = suite; this.voileVu.mettre(true); }", "this.suite = suite; ecranChange(CHANGE_LONG); this.voileVu.mettre(true); }"),
 ("		repondre(oui) { const f = this.suite; this.suite = null; this.voileVu.mettre(false);", "		repondre(oui) { const f = this.suite; this.suite = null; ecranChange(CHANGE_LONG); this.voileVu.mettre(false);"),
 # J6 P2
 ("			if (n % 10 === 0) { this.vol.restaurer(); }\n", "			if (n % 10 === 0) { this.vol.restaurer(); }\n			/* deux secondes apres l'ouverture, tablette allumee ou non : le jeu met deux secondes a se brancher, elles ne seront plus prises sur la premiere recherche de terrain */\n			if (n === 20) { Terrains.preparer(); }\n			if (this.vol.plan !== this.planVu) { this.planVu = this.vol.plan; this.perfs.planChange(this.planVu); }\n"),
 # J5
 ("				if (Math.round(V.unites) !== U.code) { this.changerUnites(borner(Math.round(V.unites), 0, 7)); }\n", "				/* une valeur hors de 0 a 7 est d'abord ramenee dans la plage, sinon elle ne serait jamais egale et l'ecran serait refait deux fois par seconde */\n				const u = borner(Math.round(V.unites), 0, 7);\n				if (u !== U.code) { this.changerUnites(u); }\n"),
 # P15
 ("nb = L.filter(a => a.n >= 2).length;\n				this.puce.mettre(nb ? (nb > 1 ? nb + \" alerts\" : L[0].t) : this.relie ? \"No alerts\" : \"No system data\", nb ? String(grave) : this.relie ? \"0\" : \"2\");\n",
  "nb = L.filter(a => a.n >= 2).length;\n				/* un message blanc n'est pas une alerte, mais \"No alerts\" en vert ferait croire qu'il n'y a rien a lire */\n				this.puce.mettre(nb ? (nb > 1 ? nb + \" alerts\" : L[0].t) : !this.relie ? \"No system data\" : L.length > 1 ? L.length + \" messages\" : L.length ? L[0].t : \"No alerts\", nb ? String(grave) : !this.relie ? \"2\" : L.length ? \"1\" : \"0\");\n"),
 ("cran: cran, couper: couper\n", "cran: cran, couper: couper,\n		ecartsLimites: ecartsLimites, masseHaut: masseHaut, heures: heures, autonomie: autonomie, TABLE_VR: TABLE_VR, PIECES: PIECES, aideImport: aideImport, troncons: troncons\n"),
])

# ------------------------------------------------------------------ couleurs
rempl("TBM960_Tablette.css", [
 ("#Tablette .puceAlarme[etat=\"2\"] {", "#Tablette .puceAlarme[etat=\"1\"] { background: #0b0f14; border-color: #a9b6c3; color: #ffffff; }\n#Tablette .puceAlarme[etat=\"2\"] {"),
], R)

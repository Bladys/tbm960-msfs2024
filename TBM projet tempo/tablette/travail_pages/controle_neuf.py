import pathlib, os
D = pathlib.Path(__file__).resolve().parent.parent / "ecran2" / "essai"
def retouche(nom, liste):
    f = D / nom; t = f.read_text(encoding="utf-8")
    for a, b in liste:
        assert t.count(a) == 1, (nom, t.count(a), a[:110]); t = t.replace(a, b)
    n = f.with_name(nom + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(nom, len(t))
retouche("faux_msfs.js", [("const FAUX = { v: {}, journal: [], horsContrat: {}, connus: null, unites: {}, lectures: 0 };\n", "const FAUX = { v: {}, journal: [], horsContrat: {}, connus: null, unites: {}, lectures: 0, erreurs: [] };\nconsole.error = (f => function (...a) { FAUX.erreurs.push(a.join(\" \").slice(0, 300)); f.apply(console, a); })(console.error);\n")])
retouche("etats.js", [
 ("	async importer() { await this.appuyer(\"vol-importer\"); await BANC.attendre(1500); BANC.i.messageVu.mettre(false); }\n", "	/* le message reste affiche : il est controle avec le reste */\n	async importer() { await this.appuyer(\"vol-importer\"); await BANC.attendre(1500); }\n"),
 ("const L = ETATS.L, plan = f => async E => { await E.importer(); if (f) { await f(E); } }", "const L = ETATS.L, plan = f => async E => { await E.importer(); if (FAUX.reponseBonne) { await BANC.attendre(6500); } if (f) { await f(E); } }"),
])
retouche("faux_reseau.js", [("	const t = JSON.stringify(q);\n	return", "	const t = JSON.stringify(q);\n	FAUX.reponseBonne = [\"inconnu\", \"aucun\", \"abime\"].indexOf(r) < 0;\n	return")])
retouche("controle.js", [
 ("""   CONTROLE.tout()          : textes, contrastes et boutons, toutes les pages et tous les cas. Rend les defauts seulement.
   await CONTROLE.anglais() : restes de francais, dans tout le texte affiche puis dans les chaines du fichier construit. Rien a relire = deux listes vides. */
""", """   await CONTROLE.complet()  : tout ce qui suit, et un seul resultat ; "defauts" vide = rien a corriger.
   CONTROLE.tout()           : textes et contrastes, toutes les pages et tous les cas. Rend les defauts seulement.
   await CONTROLE.etats()    : pareil pour tous les etats de etats.js (plan, chargement, performances, clavier, reglages).
   CONTROLE.comparer(cas)    : appuie sur chaque bouton de chaque page et compare ce qui est ecrit avec le contrat.
   await CONTROLE.ecritures(): appuie sur chaque bouton des etats de ECRIVENT ; rien d'autre que la liste ne doit etre ecrit.
   await CONTROLE.anglais()  : restes de francais, dans tout le texte affiche puis dans les chaines du fichier construit. Rien a relire = deux listes vides. */
"""),
 ("""		const voile = this.visible(t.querySelector(".voile"));
""", """		const voile = Array.from(t.querySelectorAll(".voile")).some(e => this.visible(e));
"""),
 ("""			if (voile && couche === 0 && e.closest(".zone")) { return; }
""", """			if (voile && couche === 0 && e.closest(".zone, .couche")) { return; }
"""),
 (""".map(e => ({ e: e, r: e.getBoundingClientRect() }));
		boutons.forEach""", """.map(e => ({ e: e, r: e.getBoundingClientRect(), couche: e.closest(".voile") ? 2 : 0 }));
		boutons.forEach"""),
 (""".closest(".btn, .place, .tuile, .alarme, .cuve, .puce, .question, .message, .verdict, .carte, .entree, .bandeau")""", """.closest(".btn, .place, .tuile, .alarme, .cuve, .puce, .afficheur, .question, .message, .verdict, .carte, .entree, .bandeau")"""),
 ("if (a.couche === 0 && !b.e.contains(a.e)", "if (a.couche === b.couche && !b.e.contains(a.e)"),
 ("""	preparer(cas, page) { AVION.commencer(cas); BANC.i.repondre(false);""", """	preparer(cas, page) { const T = BANC.i, O = T.constructor.outils; AVION.commencer(cas); T.repondre(false); T.vol = new O.Vol(); T.charge = new O.Charge(); T.perfs = new O.Fiches(T.V); T.differes = [];"""),
 ("""filter(e => this.visible(e) && (e.closest(".zone") || p === 1))""", """filter(e => this.visible(e) && (e.closest(".zone, .couche") || p === 1))"""),
 ("""				const v = document.querySelector("#Tablette .voile");
				let q = "";
""", """				const v = BANC.i.voile, c = BANC.i.clavier;
				let q = "";
				if (c.ouvert) { q = "clavier ; "; this.appuyer(ETATS.bouton("clavier-annuler"), sorte); if (this.visible(c.voile)) { q += "ANNULER N'ANNULE PAS ; "; } }
				if (BANC.i.panneauOuvert) { q = "panneau ; "; }
"""),
 ("""		for (let i = 1; i <= 8; i++) { o["menu-" + i] = i === 1 ? "" : n("TAB_PAGE", i); o["masse-poste-" + i] = ""; }
		o["accueil-moteur"] = n("TAB_PAGE", 2); o["accueil-perfs"] = n("TAB_PAGE", 7); o["moteur-entretien"] = n("TAB_PAGE", 5);
""", """		for (let i = 1; i <= 9; i++) { o["menu-" + i] = i === 1 ? "" : n("TAB_PAGE", i); if (i < 9) { o["masse-poste-" + i] = ""; } }
		o["accueil-moteur"] = n("TAB_PAGE", 3); o["accueil-perfs"] = n("TAB_PAGE", 8); o["moteur-entretien"] = n("TAB_PAGE", 6);
		/* sans identifiant ni plan : trois refus expliques, et le grand bouton ouvre les reglages */
		["vol-importer", "vol-effacer"].forEach(k => { o[k] = "refus"; }); o["vol-grand"] = n("TAB_PAGE", 9); [1, 2, 3].forEach(i => { o["vol-onglet-" + i] = ""; });
"""),
 ("""		["moment", "masse-moins", "masse-plus", "altitude-moins", "altitude-plus", "temperature-moins", "temperature-plus", "vent-moins", "vent-plus", "piste", "separateur"].forEach(k => { o["perfs-" + k] = ""; });
""", """		o["masse-repartir"] = chargement ? "panneau ; " : "refus";
		/* la page Performance n'ecrit rien dans l'avion */
		["sens-1", "sens-2", "separateur", "etat-moins", "etat-plus", "etat"].concat(...["piste", "air", "avion"].map(b => [1, 2, 3].map(i => b + "-source-" + i))).forEach(k => { o["perfs-" + k] = ""; });
		["longueur", "de", "vent", "temp", "qnh", "masse"].forEach(k => { o["perfs-" + k] = "clavier ; "; o["perfs-" + k + "-moins"] = o["perfs-" + k + "-plus"] = ""; });
		["terrain", "cap", "altitude"].forEach(k => { o["perfs-" + k] = "clavier ; "; }); o["perfs-nom"] = "refus";
		o["reglages-onglet-1"] = o["reglages-onglet-2"] = "";
"""),
 ("""q = /^question ; /.test(A[k]) ? "question ; " : "",""", """q = (/^(question|clavier|panneau) ; /.exec(A[k]) || [""])[0],"""),
 ("""!/refused|moving|running|turning|engaged|flight/i.test(dit)""", """!/refused|moving|running|turning|engaged|flight|No SimBrief ID|Choose an airport/i.test(dit)"""),
 ("""		T.messageVu.mettre(false); T.ouvrir(5); BANC.avancer(600);
""", """		T.messageVu.mettre(false); T.ouvrir(O.PAGE.entretien); BANC.avancer(600);
"""),
 ("""questions += this.visible(document.querySelector("#Tablette .voile")) ? 1 : 0;""", """questions += this.visible(T.voile) ? 1 : 0;"""),
 ("""	tout() {
		const d = {},""", """	/* textes affiches depuis le debut : relus par anglais() */
	vus: new Set(),
	releve() { const m = document.createTreeWalker(document.querySelector("#Tablette"), NodeFilter.SHOW_TEXT); while (m.nextNode()) { const t = m.currentNode.nodeValue.trim(); if (t) { this.vus.add(t); } } },
	/* un ecran : textes et contrastes */
	ecran(k, d) { const c = this.contrastes(); this.textes().concat(c.d.map(x => "contraste " + x)).forEach(x => { d[x] = d[x] || k; }); this.releve(); this.bas = Math.min(this.bas || 99, c.bas); },
	/* tous les etats, dans les deux systemes d'unites. filtre : seulement les noms qui le contiennent */
	async etats(filtre) {
		const d = {}, noms = Object.keys(ETATS.L).filter(k => !filtre || k.indexOf(filtre) >= 0);
		FAUX.erreurs.length = 0; this.bas = 99;
		for (const nom of noms) { for (const u of [0, 7]) { try { await ETATS.aller(nom, u); this.ecran(nom + " unites " + u, d); } catch (e) { d[nom + " unites " + u + " : " + e] = "etat non atteint"; } } }
		return { etats: noms.length, ecransVus: 2 * noms.length, contrasteLePlusBas: Math.round(this.bas * 10) / 10, defauts: d, erreurs: Array.from(new Set(FAUX.erreurs)) };
	},
	/* etats dont on presse chaque bouton, et les seuls boutons qui ont le droit d'ecrire. "?" : apres une question */
	ECRIVENT: {
		"vol-sans-plan": {}, "vol-bon": { "vol-decollage": ["TAB_PAGE = 8"], "vol-atterrissage": ["TAB_PAGE = 8"] }, "vol-route": {}, "vol-meteo": {},
		"charge-tout": { "charge-confirmer": 10 }, "charge-masse": { "charge-confirmer": 8 }, "charge-carburant": { "charge-confirmer": 2 }, "charge-main": { "charge-confirmer": 10 },
		"perf-simulateur": {}, "perf-composantes": {}, "perf-altitude": {}, "perf-pistes": {}, "perf-clavier-terrain": {}, "perf-clavier-temp": {}, "perf-clavier-qnh": {},
		"reglages-masque": { "reglages-id-supprimer": ["SIMBRIEF_ID = 0"] }, "reglages-saisie": { "reglages-id-enregistrer": ["SIMBRIEF_ID = 123456"] }
	},
	async ecritures(filtre) {
		const d = []; let n = 0;
		for (const etat of Object.keys(this.ECRIVENT).filter(k => !filtre || k.indexOf(filtre) >= 0)) {
			await ETATS.aller(etat, 0);
			const clavier = BANC.i.clavier.ouvert, noms = Array.from(document.querySelectorAll("#Tablette [nom]")).filter(e => this.visible(e) && e.closest(clavier ? ".voile" : ".zone, .couche")).map(e => e.getAttribute("nom"));
			for (const nom of noms) {
				await ETATS.aller(etat, 0); FAUX.journal.length = 0; n++;
				HORLOGE.decal += 1000; await ETATS.appuyer(nom);
				if (this.visible(BANC.i.voile)) {
					if (FAUX.journal.length) { d.push(etat + ", " + nom + " : ecrit avant l'accord"); }
					await ETATS.appuyer("question-annuler"); if (FAUX.journal.length) { d.push(etat + ", " + nom + " : annuler n'annule pas"); }
					HORLOGE.decal += 1000; await ETATS.appuyer(nom); await ETATS.appuyer("question-confirmer");
				}
				await BANC.attendre(1500);
				const a = this.ECRIVENT[etat][nom] || [], j = FAUX.journal.slice(), bon = typeof a === "number" ? j.length === a && j.every(x => /^(PAYLOAD STATION WEIGHT|FUELSYSTEM TANK QUANTITY):/.test(x)) : j.length === a.length && a.every((x, i) => j[i].indexOf("L:1:TBM960_" + x + " ") === 0);
				if (!bon) { d.push(etat + ", " + nom + " : attendu " + JSON.stringify(a) + ", ecrit " + JSON.stringify(j)); }
			}
		}
		return { boutons: n, ecarts: d };
	},
	async complet() {
		const r = { tout: this.tout(), etats: await this.etats(), boutons: this.CAS.map(c => this.comparer(c)).concat(this.comparer("parking", "souris"), this.comparer("parking", "click")), ecritures: await this.ecritures(), messages: await this.messages(), anglais: await this.anglais() };
		return r;
	},
	tout() {
		const d = {},"""),
 ("""				[600, 6000, 14000].forEach(ms => { BANC.avancer(ms); n++; note(cas""", """				[600, 6000, 14000].forEach(ms => { BANC.avancer(ms); n++; this.releve(); note(cas"""),
 ("""		const vus = new Set(), racine = document.querySelector("#Tablette"), O =""", """		if (!this.vus.size) { this.tout(); await this.etats(); }
		const vus = this.vus, O ="""),
 ("""		this.CAS.forEach(cas => [0, 7].forEach(u => {
			AVION.commencer(cas); AVION.l("TAB_UNITES", u); BANC.avancer(1200);
			for (let p = 1; p <= this.pages(); p++) { BANC.i.ouvrir(p); [600, 6000, 14000].forEach(ms => { BANC.avancer(ms); const m = document.createTreeWalker(racine, NodeFilter.SHOW_TEXT); while (m.nextNode()) { const t = m.currentNode.nodeValue.trim(); if (t) { vus.add(t); } } }); }
		}));
""", ""),
 ("""alarmes refus bon attente requis page champ hidden""", """alarmes refus bon juste attente requis page champ plan avion piste air main sim decollage atterrissage passagers pilote copilote bagages gallons etape longueur cap de axe travers temp hidden"""),
])

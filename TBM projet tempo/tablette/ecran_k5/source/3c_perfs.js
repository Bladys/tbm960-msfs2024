	/* ---------- 8. Performances ---------- */

	const SOURCES = { main: 0, sim: 1, plan: 2 };
	const PISTES_PAR_ECRAN = 14;
	const ECART_PLAN = 50;                             /* lb [E] : au-dela, l'avion n'est plus charge comme le plan */
	const HPA_PAR_POUCE = 33.863886;                   /* hectopascals par pouce de mercure */

	/* tout suit chaque saisie : pas de bouton "calculer". Les valeurs et les calculs sont dans T.perfs (Fiches) ; ici, seulement l'affichage */
	class PagePerfs {
		constructor(r, T) {
			this.T = T;
			this.cle = "";
			this.debut = 0;
			const P = T.perfs, z = boite(r, "", 0, 0, 1220, 864), v = boite(r, "", 0, 0, 1220, 864);
			this.principal = new Vu(z); this.liste = new Vu(v, false);
			this.listeOuverte = false;
			this.sens = new Choix(z, 0, 0, 396, 64, "perfs-sens", ["Takeoff", "Landing"], i => { P.sens = i ? "atterrissage" : "decollage"; P.version++; P.completer(T.vol.plan); this.maj(T.V, 0); }, "t28");
			this.bandeau = new Texte(z, "t30 gras c verdict", 412, 0, 808, 64);

			const plan = () => T.vol.plan, touche = f => () => { f(); this.maj(T.V, 0); };
			const bloc = (i, titre, cle, sources) => {
				const c = carte(z, i * 412, 76, 396, 410);
				etiquette(c, "t28 gras g", 16, 4, 360, 36, titre);
				return { c: c, dit: new Texte(c, "t24 g", 16, 40, 366, 30), choix: new Choix(c, 10, 74, 372, 60, "perfs-" + cle + "-source", ["Manual", "Simulator", "SimBrief"], k => { sources[k](); this.maj(T.V, 0); }, "t24") };
			};
			const saisie = (b, x, y, l, cle, nom, pas) => new Saisie(b.c, x, y, l, 62, "perfs-" + cle, nom, pas ? s => { P.pas(cle, s); this.maj(T.V, 0); } : null, () => this.saisir(cle));

			const p = this.piste = bloc(0, "Runway", "piste", [() => P.manuel("piste"), () => P.pisteSim(), () => P.pistePlan(plan())]);
			this.sTerrain = new Saisie(p.c, 10, 142, 182, 62, "perfs-terrain", "Airport", null, () => T.clavier.ouvrir({ code: true, titre: "Airport ICAO code", texte: P.ici.piste.icao, aide: "Runways come from the simulator", longueur: 8, valider: t => { if (!/^[A-Z0-9]{2,8}$/.test(t)) { return "2 to 8 letters or digits"; } P.pisteCode(t); return ""; } }));
			this.sPiste = new Saisie(p.c, 200, 142, 182, 62, "perfs-nom", "Runway", null, () => {
				const q = P.ici.piste;
				if (q.attend) { T.dire("Airport loading: wait a moment.", "attente"); return; }
				if (!q.terrain) { T.dire("Choose an airport first.", "refus"); return; }
				this.debut = 0; this.ouvrirListe(true);
			});
			this.sLongueur = saisie(p, 10, 208, 372, "longueur", "Length", true);
			this.sEtat = new Saisie(p.c, 10, 274, 372, 62, "perfs-etat", "Condition", touche2 => { P.etatPiste(touche2); this.maj(T.V, 0); }, touche(() => P.etatPiste(1)));
			this.sCap = saisie(p, 10, 340, 182, "cap", "Heading, true", false);
			this.sAltitude = saisie(p, 200, 340, 182, "altitude", "Elevation", false);

			/* deux saisies possibles pour le vent et pour la pression : la meme place, une seule visible */
			const a = this.air = bloc(1, "Wind and weather", "air", [() => P.manuel("air"), () => P.airSim(), () => P.airPlan(plan())]);
			const double = (y, k1, n1, k2, n2) => {
				const c1 = boite(a.c, "", 0, y, 392, 62), c2 = boite(a.c, "", 0, y, 392, 62);
				return [new Vu(c1), new Vu(c2, false), saisie({ c: c1 }, 10, 0, 372, k1, n1, true), saisie({ c: c2 }, 10, 0, 372, k2, n2, true)];
			};
			this.dDe = double(142, "de", "Wind from, true", "axe", "Headwind");
			this.dVent = double(208, "vent", "Wind speed", "travers", "Crosswind");
			this.sTemp = saisie(a, 10, 274, 372, "temp", "Temperature", true);
			this.dQnh = double(340, "qnh", "QNH", "altP", "Pressure altitude");

			const v2 = this.avion = bloc(2, "Airplane", "avion", [() => P.manuel("avion"), () => P.avionSim(), () => P.avionPlan(plan())]);
			this.sMasse = saisie(v2, 10, 142, 372, "masse", "Weight", true);
			this.sSep = new Saisie(v2.c, 10, 208, 372, 62, "perfs-separateur", "INERT SEP", null, touche(() => P.separateur()));
			boite(v2.c, "filet", 16, 280, 360, 2);
			/* montee initiale au decollage, remise des gaz a l'atterrissage : la premiere ligne le dit */
			this.monteeNom = new Texte(v2.c, "t24 leg g", 16, 284, 200, 40);
			this.montee = ["", "Rate of climb", "Time per 1,000 ft"].map((t, i) => { if (t) { etiquette(v2.c, "t24 leg g", 16, 284 + i * 40, 200, 40, t); } return new Texte(v2.c, "t26 gras d", 190, 284 + i * 40, 190, 40); });

			/* piste a l'echelle : roulage, distance jusqu'a 50 ft, longueur */
			const d = carte(z, 0, 498, 640, 172);
			this.legendes = [["p-roulage", "Ground roll"], ["p-air", "To 50 ft"], ["p-piste", "Runway"]].map((q, i) => { boite(d, "pastille " + q[0], 18 + i * 206, 14, 16, 16); return { nom: q[1], t: new Texte(d, "t24 g", 40 + i * 206, 6, 180, 32) }; });
			const s = dessin(d, 0, 0, 636, 168);
			this.g = { x: 18, l: 600 };
			this.dPiste = new Attribut(forme(s, "path", "piste", { d: "M0 0" }), "d");
			this.dAxe = new Attribut(forme(s, "path", "piste-axe", { d: "M0 0" }), "d");
			this.dRoulage = new Attribut(forme(s, "path", "b-roulage", { d: "M0 0" }), "d");
			this.dAir = new Attribut(forme(s, "path", "b-air", { d: "M0 0" }), "d");
			this.dHors = new Attribut(forme(s, "path", "b-hors", { d: "M0 0" }), "d");
			this.seuil = new Texte(d, "t26 gras g", 40, 52, 120, 44);
			this.echelle = new Texte(d, "t24 leg c", 18, 134, 600, 30);

			const nt = carte(z, 656, 498, 564, 172);
			this.notes = [0, 1, 2, 3, 4].map(i => new Texte(nt, "t24 g", 16, 8 + i * 31, 530, 30));

			this.tuiles = [0, 1, 2, 3, 4, 5, 6, 7].map(i => { const t = boite(z, "tuile", i * 153, 682, 149, 112); return { n: new Texte(t, "t24 leg c", 0, 6, 149, 28), v: new Texte(t, "t36 gras c", 0, 36, 149, 42), s: new Texte(t, "t24 leg c", 0, 78, 149, 28) }; });
			const f = boite(z, "carte", 0, 804, 1220, 60);
			this.source = new Texte(f, "t24 leg c", 10, 0, 1196, 56);

			/* choix de la piste parmi celles du terrain */
			this.listeTitre = new Texte(v, "t32 gras g", 8, 0, 1200, 64);
			this.choix = [];
			for (let i = 0; i < PISTES_PAR_ECRAN; i++) {
				const b = new Bouton(v, (i % 2) * 614, 76 + Math.floor(i / 2) * 98, 606, 90, "perfs-choix-" + (i + 1), "", () => {
					/* la piste ecrite sur ce bouton, pas celle qui a pris son rang ; si le terrain a change, la liste se ferme */
					const q = this.choix[i].p;
					if (q && P.ici.piste.terrain === this.terrainListe) { P.choisirPiste(q); }
					this.ouvrirListe(false);
				});
				this.choix.push({ p: null, vu: new Vu(b.e, false), etat: b.etat, nom: new Texte(b.e, "t40 gras g", 24, 0, 110, 86), l1: new Texte(b.e, "t26 gras g", 140, 8, 450, 34), l2: new Texte(b.e, "t24 g", 140, 44, 450, 32) });
			}
			new Bouton(v, 0, 782, 300, 76, "perfs-liste-retour", "Back", () => this.ouvrirListe(false));
			this.plus = new Bouton(v, 920, 782, 300, 76, "perfs-liste-suite", "More", () => { const t = P.ici.piste.terrain; if (!t || t !== this.terrainListe) { this.ouvrirListe(false); return; } const n = t.pistes.length; this.debut = this.debut + PISTES_PAR_ECRAN < n ? this.debut + PISTES_PAR_ECRAN : 0; this.peindreListe(); });
			this.plusVu = new Vu(this.plus.e, false);
		}
		/* premiere ouverture au sol : l'avion, l'air autour de lui et la piste devant lui ; ensuite l'air est relu a chaque ouverture, tant que le pilote n'a rien change */
		demarrer() {
			const P = this.T.perfs, V = this.T.V;
			this.cle = "";
			this.ouvrirListe(false);
			if (!P.ouverte) { P.ouverte = true; P.sens = V.sol > 0.5 ? "decollage" : "atterrissage"; if (V.sol > 0.5) { P.airSim(); P.pisteSim(); } }
			else if (P.ici.air.source === "sim" && P.ici.air.autour && V.sol > 0.5) { P.airSim(); }
		}
		saisir(cle) {
			const T = this.T, P = T.perfs, d = CHAMPS[cle], fini = x => { P.fixer(cle, x); this.maj(T.V, 0); }, passer = (texte, vers) => [texte, () => { if (vers) { vers(); } }];
			const plus = {};
			if (cle === "de" || cle === "vent") { plus.autre = passer("Enter headwind and crosswind instead", () => { P.composantes(true); this.saisir("axe"); }); }
			if (cle === "axe" || cle === "travers") { plus.autre = passer("Enter direction and speed instead", () => { P.composantes(false); this.saisir("de"); }); }
			if (cle === "altP") { plus.autre = passer("Enter QNH instead", () => this.saisir("qnh")); }
			if (cle === "qnh") {
				/* hectopascals, ou pouces de mercure : les deux plages ne se touchent pas */
				plus.autre = passer("Enter pressure altitude instead", () => this.saisir("altP"));
				const bas = Math.ceil(d.min / HPA_PAR_POUCE * 100 - 1e-6) / 100, haut = Math.floor(d.max / HPA_PAR_POUCE * 100 + 1e-6) / 100, plage = milliers(d.min) + " to " + milliers(d.max) + " hPa, or " + bas.toFixed(2) + " to " + haut.toFixed(2) + " inHg";
				plus.point = true; plus.longueur = 5; plus.aide = plage;
				plus.valider = t => { const x = Number(t), h = x < 100 ? x * HPA_PAR_POUCE : x; if (!(h >= d.min && h <= d.max)) { return "Outside " + plage; } fini(h); return ""; };
			}
			saisirNombre(T, d, P.lire(cle), fini, plus);
		}
		ouvrirListe(oui) { if (oui !== this.listeOuverte) { ecranChange(); } this.listeOuverte = oui; this.principal.mettre(!oui); this.liste.mettre(oui); if (oui) { this.peindreListe(); } else { this.choix.forEach(c => c.vu.mettre(false)); this.plusVu.mettre(false); this.cle = ""; this.maj(this.T.V, 0); } }
		peindreListe() {
			const P = this.T.perfs, F = P.ici, t = this.terrainListe = F.piste.terrain, a = F.air;
			this.listeTitre.mettre(t.icao + "  " + couper(t.nom, 40) + ": choose a runway");
			this.choix.forEach((c, i) => {
				const p = c.p = t.pistes[this.debut + i] || null;
				c.vu.mettre(!!p);
				if (!p) { return; }
				const w = a.composantes || !connu(a.vent) ? null : ventPiste(a.de, a.vent, p.capVrai, a.variable), x = w ? Math.round(w.axe) : 0, y = w ? Math.round(w.travers) : 0;
				c.etat.mettre(p.nom === F.piste.nom ? "choisi" : "");
				c.nom.mettre(p.nom);
				c.l1.mettre(distance(P.longueurDe(p, F.sens)) + ", " + p.surface.toLowerCase() + (p.piste === null ? ": not in manual" : ""));
				c.l2.mettre(!w ? "Wind not set" : a.vent === 0 ? "Wind calm" : (x < 0 ? "Tailwind " : "Headwind ") + Math.abs(x) + " kt, crosswind " + y + " kt" + (w.cote === "L" ? " from left" : w.cote === "R" ? " from right" : ""));
			});
			this.plusVu.mettre(t.pistes.length > PISTES_PAR_ECRAN);
		}
		maj(V, n) {
			if (n % 2) { return; }
			const P = this.T.perfs, F = P.ici, b = F.piste, a = F.air, v = F.avion, plan = this.T.vol.plan, sol = V.sol > 0.5, maintenant = Date.now() / 1000;
			/* le terrain a change sous la liste : ses pistes ne sont plus celles de la fiche */
			if (this.listeOuverte) { if (b.terrain !== this.terrainListe) { this.ouvrirListe(false); } return; }
			/* recalcul seulement si une donnee a change de facon visible : l'avion, suivi en direct, est arrondi, et l'age du plan compte en heures */
			const m = P.avion(F), cle = [P.version, P.sens, Math.round(m.masse / 5), Math.round(V.masse / 20), sol, m.separateur, U.code, !!plan, Math.floor(maintenant / 3600)].join("/");
			if (cle === this.cle) { return; }
			this.cle = cle;
			const X = P.resultat(), R = X.R, decolle = F.sens === "decollage", ou = (x, f) => connu(x) ? f(x) : RIEN, bon = R && !R.refus;
			this.sens.mettre(decolle ? 0 : 1);
			const peindreBloc = (q, x, secours) => { q.dit.mettre(x.dit || secours, x.attend ? "cyan" : x.ton); q.choix.mettre(x.attend || SOURCES[x.source] === undefined ? -1 : SOURCES[x.source], k => k === 2 && !this.T.vol.plan); };
			peindreBloc(this.piste, b, "No runway chosen"); peindreBloc(this.air, a, "No weather yet"); peindreBloc(this.avion, v, "Live from the airplane");

			this.sTerrain.v.mettre(b.icao || RIEN, b.icao ? "blanc" : "gris");
			this.sPiste.v.mettre(b.nom || RIEN, b.nom ? "blanc" : "gris");
			this.sLongueur.v.mettre(ou(b.longueur, x => milliers(nLongueur(x)) + " " + uniteLongueur()), connu(b.longueur) ? "blanc" : "ambre");
			this.sEtat.v.mettre(b.etat === null ? couper(b.surface || "Unknown", 12) + ": no data" : PISTES[b.etat][0], b.etat === null ? "ambre" : b.etatMain ? "cyan" : "blanc");
			this.sCap.v.mettre(ou(b.cap, x => trois(Math.round(x) || 360) + "\u00b0"), "blanc");
			this.sAltitude.v.mettre(ou(b.altitude, x => milliers(x) + " ft"), "blanc");

			const variable = a.variable && !a.composantes;
			this.dDe[0].mettre(!a.composantes); this.dDe[1].mettre(a.composantes); this.dVent[0].mettre(!a.composantes); this.dVent[1].mettre(a.composantes);
			this.dDe[2].v.mettre(variable ? "variable" : connu(a.de) ? trois(Math.round(a.de) || 360) + "\u00b0" : a.vent === 0 ? "calm" : RIEN, variable || connu(a.de) || a.vent === 0 ? "blanc" : "ambre");
			this.dVent[2].v.mettre(ou(a.vent, x => Math.round(x) + " kt" + (a.rafales ? ", gusts " + Math.round(a.rafales) : "")), connu(a.vent) ? "blanc" : "ambre");
			this.dDe[3].v.mettre(ou(a.axe, x => Math.round(x) + " kt" + (x < 0 ? ", tail" : "")), !connu(a.axe) || a.axe < 0 ? "ambre" : "blanc");
			this.dVent[3].v.mettre(ou(a.travers, x => Math.round(x) + " kt"), connu(a.travers) ? "blanc" : "ambre");
			this.sTemp.v.mettre(ou(a.temp, x => { const e = X.alt === null ? null : Math.round(x - isa(X.alt)); return Math.round(x) + " \u00b0C" + (e === null ? "" : ", ISA " + (e < 0 ? "-" : "+") + Math.abs(e)); }), connu(a.temp) ? "blanc" : "ambre");
			/* altitude-pression donnee par l'avion ou tapee : c'est elle qui sert, et le QNH n'est qu'un rappel */
			const directe = P.directe(F), altitudeSeule = directe && (!connu(a.qnh) || a.source === "main"), pa = X.alt === null ? "" : milliers(10 * Math.round(X.alt / 10)) + " ft";
			this.dQnh[0].mettre(!altitudeSeule); this.dQnh[1].mettre(altitudeSeule);
			this.dQnh[2].titre.mettre(pa ? "QNH (PA " + pa + ")" : "QNH"); this.dQnh[2].v.mettre(ou(a.qnh, x => Math.round(x) + " hPa"), connu(a.qnh) ? "blanc" : "ambre");
			this.dQnh[3].v.mettre(pa || RIEN, "blanc");

			this.sMasse.v.mettre(masse(X.masse), X.rampe ? "ambre" : "blanc");
			this.sSep.v.mettre(X.separateur ? "ON" : "OFF", X.separateur ? "cyan" : "blanc");

			/* montee initiale [O 5.10.1] ou remise des gaz, train sorti et volets LDG [O 5.10.10] : meme masse, meme altitude, meme temperature */
			const pf = X.alt !== null && connu(a.temp) ? performances({ masse: X.calcul, alt: X.alt, temp: a.temp, vent: 0, piste: 0, separateur: X.separateur }) : null, mt = pf && (decolle ? pf.montee : pf.remise), vz = mt && !mt.refus ? mt.vz : null;
			this.monteeNom.mettre(decolle ? "Climb speed" : "Go-around speed");
			this.montee[0].mettre(decolle ? "124 KIAS" : vz === null ? RIEN : mt.ias + " KIAS", "blanc");
			this.montee[1].mettre(!mt ? RIEN : vz === null ? "no table" : milliers(10 * Math.round(vz / 10)) + " ft/min", mt && vz === null ? "ambre" : "blanc");
			this.montee[2].mettre(vz === null ? RIEN : chrono(Math.round(60000 / vz)) + " min", "blanc");

			/* bandeau : une phrase, qui nomme la limite. Rouge : interdit ou trop court. Ambre : marge faible, ou piste assez longue avec une reserve, ecrite a cote */
			const manque = X.manque.concat(connu(b.longueur) || !bon ? [] : ["runway length"]), A = bon ? R.limites.map((t, i) => [t, i < R.graves ? "rouge" : "ambre"]).filter(q => !/^Margin /.test(q[0])) : [];
			/* la marge affichee est la difference des deux nombres affiches : le pilote peut la refaire. Le verdict, lui, garde les valeurs exactes */
			const pas = metres() ? 5 : 10, vu50 = bon ? pas * Math.ceil(nLongueur(R.d50) / pas - 1e-6) : 0, juge = !bon || R.marge === null ? "" : R.marge < 0 ? "court" : R.marge < 0.15 * R.d50 ? "juste" : "bon",
				ecart = juge ? Math.round(nLongueur(R.longueur)) - vu50 : 0, marge = juge === "court" ? Math.min(-1, ecart) : Math.max(0, ecart), brut = Math.floor(marge / vu50 * 100), pourcent = juge === "bon" ? Math.max(15, brut) : juge === "juste" ? Math.min(14, brut) : brut;
			let mot = "", ton = "";
			if (X.manque.length || (bon && R.etat === "")) { mot = "Missing: " + manque.join(", "); ton = "leg"; }
			else if (R.refus) { mot = R.refus; ton = "rouge"; }
			else if (R.etat === "non") { mot = A.shift()[0]; ton = "rouge"; if (juge === "court") { mot = "Runway too short by " + milliers(-marge) + " " + uniteLongueur(); } }
			else if (juge === "juste") { mot = "Short margin: " + milliers(marge) + " " + uniteLongueur() + " (+" + pourcent + "%), below 15%"; ton = "ambre"; }
			else { mot = "Runway OK, margin " + milliers(marge) + " " + uniteLongueur() + " (+" + pourcent + "%)"; ton = R.etat === "bon" ? "vert" : "ambre"; }
			this.bandeau.mettre(mot, ton);

			/* ce qui demande une decision (A), puis ce que le calcul ne compte pas, ou compte au plus prudent (G) */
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
			if (b.etat !== null && !b.etatMain && connu(b.longueur)) { N.push(["Runway counted as " + (b.etat === 0 ? "dry" : PISTES[b.etat][0].toLowerCase()) + ": check it yourself", "leg"]); }
			if (N.length > 5) { const k = N.length - 4; N.length = 4; N.push(["and " + k + " more remarks", "leg"]); }
			this.notes.forEach((l, i) => l.mettre(N[i] ? N[i][0] : "", N[i] ? N[i][1] : ""));

			/* resultats : distances arrondies vers le haut */
			const u = uniteLongueur(), nue = x => distance(x).replace(" " + u, ""), w = X.w, axe = w.axe === null ? null : Math.round(w.axe);
			const T = (decolle ? [["Rotation, VR", bon ? R.vr : null, "KIAS"], ["At 50 ft", bon ? R.v50 : null, "KIAS"]] : [["Approach", bon ? R.vapp : null, "KIAS"], ["Touchdown", bon ? R.vtoucher : null, "KIAS"]]).concat([
				["Ground roll", bon ? nue(R.roulage) : null, u], ["Over 50 ft", bon ? nue(R.d50) : null, u],
				["Margin", juge ? milliers(marge) : null, juge ? u + ", " + (marge < 0 ? "" : "+") + pourcent + "%" : u, { bon: "vert", juste: "ambre", court: "rouge" }[juge] || "blanc"],
				[axe < 0 ? "Tailwind" : "Headwind", axe === null ? null : Math.abs(axe), "kt", axe < 0 ? "ambre" : "blanc"], ["Crosswind", w.travers === null ? null : Math.round(w.travers), "kt" + (w.cote === "L" ? ", from left" : w.cote === "R" ? ", from right" : ""), w.travers > 20.05 ? "ambre" : "blanc"],
				decolle ? ["Torque", bon ? Math.round(R.couple) : null, "%, brakes off"] : ["Stall, LDG", bon ? R.vs : null, "KIAS"]]);
			this.tuiles.forEach((t, i) => { const q = T[i], vide = q[1] === null; t.n.mettre(q[0]); t.v.mettre(vide ? RIEN : String(q[1]), vide ? "gris" : q[3] || "blanc"); t.s.mettre(vide ? "" : q[2]); });
			this.dessiner(bon ? R : null, b, decolle);
			this.source.mettre(decolle ? "Manual tables 5.9 and 5.10.1: flaps TO, short takeoff procedure, level runway. For simulation use only." : "Manual tables 5.14 and 5.10.10: flaps LDG, maximum braking without reverse, level runway. For simulation use only.");
		}
		/* de gauche a droite, dans le sens du mouvement. Au decollage : roulage puis montee a 50 ft ; a l'atterrissage : descente depuis 50 ft puis roulage */
		dessiner(R, b, decolle) {
			const g = this.g, L = connu(b.longueur) ? b.longueur : 0, d50 = R ? R.d50 : 0, k = g.l / Math.max(L, d50, 1), px = x => (g.x + x * k).toFixed(1), rect = (x0, x1, y0, y1) => x1 > x0 ? "M" + px(x0) + " " + y0 + "H" + px(x1) + "V" + y1 + "H" + px(x0) + "Z" : "M0 0";
			this.dPiste.mettre(rect(0, L, 52, 96));
			this.dAxe.mettre(L ? "M" + (g.x + 70) + " 74H" + Math.max(g.x + 70, g.x + L * k - 14).toFixed(1) : "M0 0");
			const r = R ? R.roulage : 0;
			this.dRoulage.mettre(R ? decolle ? rect(0, r, 106, 122) : rect(d50 - r, d50, 106, 122) : "M0 0");
			this.dAir.mettre(R ? decolle ? rect(r, d50, 106, 122) : rect(0, d50 - r, 106, 122) : "M0 0");
			this.dHors.mettre(R && L && d50 > L ? rect(L, d50, 100, 104) : "M0 0");
			this.seuil.mettre(L ? b.nom : "");
			this.legendes[0].t.mettre("Roll " + (R ? distance(R.roulage) : RIEN)); this.legendes[1].t.mettre("50 ft " + (R ? distance(R.d50) : RIEN)); this.legendes[2].t.mettre("Rwy " + (L ? milliers(nLongueur(L)) + " " + uniteLongueur() : RIEN));
			this.echelle.mettre(!R ? "" : decolle ? "Brake release on the left" : "Threshold on the left, crossed at 50 ft");
		}
	}
	PagePerfs.cles = ["masse", "altP", "air", "vent", "ventDe", "capVrai", "separateur", "qnh", "lat", "lon"];

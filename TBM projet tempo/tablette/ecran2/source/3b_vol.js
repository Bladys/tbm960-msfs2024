	/* ---------- 2. Plan de vol ---------- */

	const RIEN = "-";
	const masseOu = lb => lb === null ? RIEN : masse(lb), trois = n => (n < 10 ? "00" : n < 100 ? "0" : "") + n;
	const niveauTexte = ft => ft === null ? RIEN : ft >= 10000 ? "FL" + trois(Math.round(ft / 100)) : milliers(ft) + " ft";
	const LIGNES_ROUTE = 12;
	const SIGNES_ROUTE = 120;                          /* route : ce qui tient sur deux lignes */
	const MASSE_LIBRE = CENTRAGE_AVANT[CENTRAGE_AVANT.length - 2][0];      /* 7394 lb : au-dessus, la masse admise au decollage depend du centrage [O 2.5] */

	class PageVol {
		constructor(r, T) {
			this.T = T;
			this.cle = "";
			this.choix = new Choix(r, 0, 0, 600, 64, "vol-onglet", ["Summary", "Nav log", "Weather"], i => { if (!T.vol.plan) { T.dire("Import a flight plan first.", "refus"); return; } T.vol.onglet = i; this.maj(T.V, 0); });
			this.effacer = new Bouton(r, 640, 0, 190, 64, "vol-effacer", "Clear plan", () => { if (!T.vol.plan) { T.dire("No flight plan to clear.", "refus"); return; } T.confirmer("Clear this flight plan?", "It is removed from the tablet only.\nYou can import it again from SimBrief.", () => T.vol.effacer()); }, "", "t26");
			this.importer = new Bouton(r, 840, 0, 380, 64, "vol-importer", "", () => this.demander(), "", "t26");

			/* sans plan */
			const v = boite(r, "carte", 0, 76, 1220, 788);
			this.videTitre = new Texte(v, "t40 gras c", 20, 270, 1176, 56);
			this.videTexte = new Texte(v, "t28 leg c multi", 110, 346, 996, 90);
			/* plus bas que les boutons d'une question (y 570 a 648 de l'ecran) : un double appui sur Confirm ne lance rien */
			this.grand = new Bouton(v, 418, 500, 380, 84, "vol-grand", "", () => { if (this.versReglages()) { T.ouvrirTiers(); } else { this.demander(); } }, "danger");

			/* resume */
			const s = boite(r, "", 0, 76, 1220, 788), a = carte(s, 0, 0, 1220, 60);
			this.nom = new Texte(a, "t36 gras g", 20, 4, 300, 48);
			this.immat = new Texte(a, "t28 g", 330, 8, 200, 40);
			this.type = new Texte(a, "t26 gras g", 540, 8, 400, 40);
			this.age = new Texte(a, "t26 d", 940, 8, 258, 40);
			this.terrains = ["Departure", "Arrival", "Alternate"].map((nom, i) => {
				const c = carte(s, i * 412, 70, 396, 142);
				etiquette(c, "t24 leg g", 20, 6, 180, 30, nom);
				return { oaci: new Texte(c, "t48 gras g", 20, 36, 210, 58), piste: new Texte(c, "t28 gras d", 200, 46, 172, 40), nom: new Texte(c, "t24 g", 20, 98, 356, 32) };
			});
			const q = carte(s, 0, 222, 1220, 96);
			this.route = new Texte(q, "t24 g libre", 20, 10, 1030, 72);
			this.routeVu = new Vu(new Bouton(q, 1066, 14, 136, 60, "vol-route-suite", "More", () => { T.vol.troncon++; T.vol.version++; this.maj(T.V, 0); }, "", "t26").e, false);
			this.tuiles = ["Cruise", "Distance", "Flight time", "Block time", "Average wind", "Temperature"].map((nom, i) => { const t = boite(s, "tuile", i * 204, 328, 200, 84); etiquette(t, "t24 leg c", 0, 6, 200, 28, nom); return new Texte(t, "t32 gras c", 0, 36, 200, 42); });
			const m = carte(s, 0, 422, 808, 282, "Weights");
			["Plan", "Manual limit", "Margin"].forEach((t, i) => etiquette(m, "t24 leg d", [230, 400, 610][i], 12, [160, 200, 174][i], 32, t));
			this.masses = ["Zero fuel weight", "Takeoff weight", "Landing weight", "Block fuel"].map((nom, i) => {
				const y = 50 + i * 46;
				boite(m, "filet", 20, y, 764, 2);
				etiquette(m, "t26 g", 20, y + 2, 230, 44, nom);
				return [new Texte(m, "t28 gras d", 230, y + 2, 160, 44), new Texte(m, "t28 d leg", 400, y + 2, 200, 44), new Texte(m, "t28 gras d", 610, y + 2, 174, 44)];
			});
			this.detail = new Texte(m, "t24 leg g", 20, 238, 764, 34);
			const c = carte(s, 824, 422, 396, 282, "Payload");
			this.chargeRefus = new Texte(c, "t24 d", 130, 10, 244, 36);
			this.charge = ["Passengers", "Baggage", "Freight", "Total in plan"].map((nom, i) => { const y = 50 + i * 46; boite(c, "filet", 20, y, 352, 2); etiquette(c, "t26 g", 20, y + 2, 170, 44, nom); return new Texte(c, "t28 gras d", 170, y + 2, 204, 44); });
			const b = (x, l, nom, texte, f) => new Bouton(s, x, 714, l, 74, "vol-" + nom, texte, f, "", "t26");
			this.chargeurs = [b(0, 200, "charge", "Load payload", () => T.charger("plan", CHARGE)), b(210, 170, "carburant", "Load fuel", () => T.charger("plan", CARBURANT)), b(390, 170, "tout", "Load all", () => T.charger("plan", TOUT))];
			b(580, 315, "decollage", "Takeoff performance", () => { T.perfs.depuisPlan("decollage", T.vol.plan); T.ouvrir(PAGE.perfs); });
			b(905, 315, "atterrissage", "Landing performance", () => { T.perfs.depuisPlan("atterrissage", T.vol.plan); T.ouvrir(PAGE.perfs); });

			/* journal de navigation : [titre, x, largeur, cote] */
			const g = boite(r, "", 0, 76, 1220, 788), h = carte(g, 0, 0, 1220, 704), COL = [["Point", 20, 170, "g"], ["Airway", 200, 150, "g"], ["Altitude", 350, 150, "d"], ["Leg", 520, 120, "d"], ["HDG mag", 660, 130, "d"], ["Wind, true", 800, 180, "d"], ["Time", 990, 90, "d"], ["Fuel left", 1080, 118, "d"]];
			COL.forEach(k => etiquette(h, "t24 leg " + k[3], k[1], 12, k[2], 32, k[0]));
			this.points = [];
			for (let i = 0; i < LIGNES_ROUTE; i++) { const y = 50 + i * 54; boite(h, "filet", 20, y, 1178, 2); this.points.push(COL.map((k, j) => new Texte(h, (j ? "t26 " : "t28 gras ") + k[3], k[1], y + 2, k[2], 52))); }
			const defile = (x, nom, texte, s2) => new Bouton(g, x, 714, 240, 74, "vol-" + nom, texte, () => { const F = T.vol, n = F.plan ? F.plan.points.length : 0, d = F.debut + s2 * LIGNES_ROUTE; if (d >= 0 && d < n) { F.debut = d; this.maj(T.V, 0); } });
			this.avant = defile(0, "avant", "Previous", -1);
			this.apres = defile(980, "apres", "Next", 1);
			this.compte = new Texte(g, "t28 c", 260, 714, 700, 74);

			/* meteo du plan */
			const w = boite(r, "", 0, 76, 1220, 788);
			this.stations = new Choix(w, 0, 0, 1220, 64, "vol-station", ["", "", ""], i => { const p = T.vol.plan; if (i === 2 && p && !p.degagement) { T.dire("No alternate in this plan.", "refus"); return; } T.vol.station = i; this.maj(T.V, 0); });
			const mt = carte(w, 0, 76, 1220, 250, "METAR"), tf = carte(w, 0, 338, 1220, 450, "TAF");
			etiquette(mt, "t24 leg d", 500, 12, 696, 32, "real weather when the plan was made");
			this.metar = new Texte(mt, "t28 g libre", 20, 52, 1176, 110);
			this.clair = new Texte(mt, "t26 gras g", 20, 196, 1176, 40);
			this.taf = new Texte(tf, "t26 g libre", 20, 52, 1176, 380);

			this.couches = [new Vu(s, false), new Vu(g, false), new Vu(w, false)];
			this.vide = new Vu(v, false);
		}
		/* vrai si le grand bouton ouvre les reglages : pas d'identifiant, ou SimBrief ne le connait pas */
		versReglages() { const F = this.T.vol; return !F.occupe && (!(this.T.V.simbrief > 0) || /Pilot ID/.test(F.erreur)); }
		demander() {
			const T = this.T, F = T.vol;
			if (F.occupe) { if (F.annuler) { F.annuler(); } return; }
			if (!(T.V.simbrief > 0)) { T.dire("No SimBrief ID: enter it in Settings.", "refus"); return; }
			F.telecharger(T.V.simbrief, true, r => T.dire(r.erreur ? r.erreur + "." : "Flight plan imported.", r.erreur ? "refus" : "bon"));
			this.maj(T.V, 0);
		}
		maj(V, n) {
			if (n % 2) { return; }
			const F = this.T.vol, p = F.plan, id = V.simbrief > 0, maintenant = Date.now() / 1000, refus = motSol(V), cle = [F.version, F.occupe, id, F.onglet, F.debut, F.station, Math.floor(maintenant / 60), refus].join("/");
			if (cle === this.cle) { return; }
			this.cle = cle;
			this.importer.mettre(F.occupe ? "Downloading... Cancel" : p ? "Import again" : "Import from SimBrief", F.occupe ? "appel" : "");
			this.effacer.etat.mettre(p ? "" : "gris");
			this.choix.mettre(p ? F.onglet : -1, () => !p);
			this.vide.mettre(!p);
			this.couches.forEach((c, i) => c.mettre(!!p && i === F.onglet));
			this.chargeurs.forEach(b => b.etat.mettre(refus ? "gris" : ""));
			this.chargeRefus.mettre(!refus ? "" : V.sol < 0.5 ? "no loading in flight" : "no loading: moving", "ambre");
			if (!p) {
				this.videTitre.mettre(F.occupe ? "Downloading from SimBrief..." : F.erreur ? F.erreur : id ? "No flight plan" : "No SimBrief ID", F.erreur && !F.occupe ? "ambre" : "blanc");
				this.videTexte.mettre(F.occupe ? "This takes up to 25 seconds." : !id ? "Enter your SimBrief ID once:\nSettings, 3rd Party Programs, SimBrief ID." : aideImport(F.erreur));
				this.grand.mettre(F.occupe ? "Cancel" : this.versReglages() ? "Open settings" : "Import from SimBrief");
				return;
			}
			[this.resume, this.journal, this.meteo][F.onglet].call(this, p, maintenant);
		}
		resume(p, maintenant) {
			const a = agePlan(p.date, maintenant), avis = autreAvion(p.type), g = p.carburant;
			this.nom.mettre(couper(p.vol || "No callsign", 15));
			this.immat.mettre(couper(p.immat || "", 12));
			this.type.mettre(avis || p.type, avis ? "ambre" : "vert");
			this.age.mettre(a[0], a[1]);
			this.terrains.forEach((t, i) => {
				const x = [p.depart, p.arrivee, p.degagement][i];
				t.oaci.mettre(x ? x.icao : RIEN, x ? "blanc" : "gris");
				t.piste.mettre(x && x.piste ? "Runway " + x.piste : "");
				t.nom.mettre(x ? couper(x.nom || "", 26) : "No alternate in this plan", x ? "blanc" : "leg");
			});
			const R = troncons(p.route || "none in this plan", SIGNES_ROUTE), k = this.T.vol.troncon % R.length;
			this.route.mettre("Route" + (R.length > 1 ? " " + (k + 1) + " of " + R.length : "") + "  " + R[k]);
			this.routeVu.mettre(R.length > 1);
			[niveauTexte(p.niveau), p.distance === null ? RIEN : milliers(p.distance) + " NM", p.duree === null ? RIEN : heures(p.duree / 3600), p.bloc === null ? RIEN : heures(p.bloc / 3600),
				p.ventMoyen === null ? RIEN : Math.round(p.ventMoyen) === 0 ? "calm" : Math.abs(Math.round(p.ventMoyen)) + " kt " + (p.ventMoyen > 0 ? "head" : "tail"), p.ecartIsa === null ? RIEN : "ISA " + (p.ecartIsa < 0 ? "-" : "+") + Math.abs(Math.round(p.ecartIsa))].forEach((t, i) => this.tuiles[i].mettre(t));
			[[p.masses.sans, MASSES.sansCarburant], [p.masses.decollage, MASSES.decollage], [p.masses.atterrissage, MASSES.atterrissage], [g.bloc, 2 * RESERVOIR * DENSITE]].forEach((q, i) => {
				const l = this.masses[i], reste = q[0] === null ? null : q[1] - q[0], trop = reste !== null && reste < -0.5, selon = i === 1 && !trop && q[0] > MASSE_LIBRE + 0.5;
				l[0].mettre(masseOu(q[0]), trop ? "rouge" : "blanc");
				/* entre 7394 et 7615 lb, la masse admise depend du centrage : le panneau de chargement le calcule */
				l[1].mettre(selon ? milliers(nMasse(MASSE_LIBRE)) + " to " + milliers(nMasse(q[1])) : masse(q[1]), selon ? "ambre" : "leg");
				l[2].mettre(reste === null ? RIEN : trop ? masseHaut(-reste) + " over" : selon ? "check C.G." : masse(reste), reste === null ? "gris" : trop ? "rouge" : selon ? "ambre" : "vert");
			});
			/* toutes les parts du bloc ; "other" : ce que le plan compte sans le nommer, pour que la somme tombe juste */
			const d = [["taxi", g.roulage], ["trip", g.etape], ["cont", g.imprevu], ["altn", g.degagement], ["reserve", g.reserve], ["extra", g.extra]].filter(q => q[1] >= 0.5), autre = d.length && g.bloc !== null ? d.reduce((x, q) => x - q[1], g.bloc) : 0;
			if (autre >= 1) { d.push(["other", autre]); }
			const t = d.map(q => q[0] + " " + milliers(nMasse(q[1]))).join(", ");
			this.detail.mettre(t ? t.charAt(0).toUpperCase() + t.slice(1) + " " + uniteMasse() : "");
			this.charge[0].mettre(p.passagers === null ? RIEN : p.passagers + (p.passagers && p.massePassager !== null ? " \u00d7 " + masse(p.massePassager) : ""));
			this.charge[1].mettre(masseOu(p.bagages)); this.charge[2].mettre(masseOu(p.fret)); this.charge[3].mettre(masseOu(p.charge));
		}
		journal(p) {
			const F = this.T.vol, n = p.points.length, fin = Math.min(n, F.debut + LIGNES_ROUTE), total = p.pointsAnnonces || n;
			this.points.forEach((l, i) => {
				const q = p.points[F.debut + i];
				(q ? [couper(q.nom || RIEN, 10), couper(q.voie || "", 9), niveauTexte(q.niveau), q.distance === null ? RIEN : milliers(q.distance) + " NM", q.cap === null ? RIEN : trois(Math.round(q.cap)) + "\u00b0", q.ventDe === null || q.vent === null ? RIEN : trois(Math.round(q.ventDe)) + "\u00b0 " + Math.round(q.vent) + " kt",
					q.temps === null ? RIEN : heures(q.temps / 3600), masseOu(q.carburant)] : ["", "", "", "", "", "", "", ""]).forEach((t, j) => l[j].mettre(t));
			});
			this.compte.mettre(n ? "Points " + (F.debut + 1) + " to " + fin + " of " + n + (total > n ? " (plan has " + total + ")" : "") : "No nav log in this plan");
			this.avant.etat.mettre(F.debut > 0 ? "" : "gris");
			this.apres.etat.mettre(fin < n ? "" : "gris");
		}
		meteo(p) {
			const F = this.T.vol, L = [p.depart, p.arrivee, p.degagement], x = L[F.station] || p.depart, m = x.metar ? lireMetar(x.metar) : null, d = [];
			["departure", "arrival", "alternate"].forEach((t, i) => this.stations.b[i].mettre((L[i] ? L[i].icao : "No") + " " + t));
			this.stations.mettre(F.station, i => !L[i]);
			this.metar.mettre(x.metar ? couper(x.metar, 240) : "No METAR in this plan.", x.metar ? "blanc" : "leg");
			if (m) {
				if (m.vent !== null) { d.push(m.vent === 0 ? "wind calm" : "wind " + (m.variable || m.de === null ? "variable " : trois(m.de) + "\u00b0 true ") + Math.round(m.vent) + " kt" + (m.rafales !== null ? " gusting " + Math.round(m.rafales) : "")); }
				if (m.temperature !== null) { d.push("temperature " + m.temperature + " \u00b0C"); }
				if (m.qnh !== null) { d.push("QNH " + Math.round(m.qnh) + " hPa"); }
				if (m.visibilite !== null) { d.push("visibility " + (m.visibilite >= 10000 ? "10 km or more" : m.visibilite >= 5000 ? Math.round(m.visibilite / 1000) + " km" : milliers(m.visibilite) + " m")); }
			}
			const t = d.join(", ");
			this.clair.mettre(t.charAt(0).toUpperCase() + t.slice(1), "cyan");
			this.taf.mettre(x.taf ? couper(x.taf, 820) : "No TAF in this plan.", x.taf ? "blanc" : "leg");
		}
	}
	PageVol.cles = ["simbrief", "masse", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8"];

	/* ---------- Panneau de chargement : ouvert depuis le plan de vol ou depuis la page Weight ---------- */
	const LIGNES_AVIS = 7;

	class PanneauCharge {
		constructor(r, T) {
			this.T = T;
			this.cle = "";
			this.verifie = false;      /* ecriture faite, relecture attendue */
			this.ecarts = [];          /* ce que le jeu n'a pas pris */
			this.debut = 0;
			this.jeton = 0;
			this.titre = new Texte(r, "t32 gras g", 8, 0, 520, 64);
			this.modes = new Choix(r, 540, 0, 680, 64, "charge-mode", ["Payload", "Fuel", "Payload and fuel"], i => { T.charge.mode = i; this.ecarts = []; this.maj(T.V, 0); });

			const c = carte(r, 0, 76, 376, 508, "To load");
			this.s = {};
			/* un champ gris ne sera pas ecrit : il le dit, au lieu de changer sans effet */
			const permis = cle => { if (this.actif(cle)) { return true; } T.dire(cle === "gallons" ? "Fuel is kept: choose Fuel to change it." : "Payload is kept: choose Payload to change it.", "refus"); return false; };
			Object.keys(SAISIES).forEach((cle, i) => {
				this.s[cle] = new Saisie(c, 10, 46 + i * 65, 352, 61, "charge-" + cle, SAISIES[cle].nom, s => { if (!permis(cle)) { return; } T.charge.pas(cle, s); this.ecarts = []; this.maj(T.V, 0); },
					() => { if (!permis(cle)) { return; } saisirNombre(T, SAISIES[cle], T.charge.v[cle], x => { T.charge.v[cle] = x; this.ecarts = []; this.maj(T.V, 0); }); });
			});

			/* ce que l'avion a, et ce qui sera ecrit */
			const p = carte(r, 388, 76, 352, 508, "Airplane");
			etiquette(p, "t24 leg d", 130, 12, 100, 32, "now"); etiquette(p, "t24 leg d", 236, 12, 98, 32, "new");
			this.postes = POSTES.map(q => q.nom).concat(["Left tank", "Right tank"]).map((nom, i) => {
				const y = 50 + i * 45;
				boite(p, "filet", 14, y, 320, 2);
				etiquette(p, "t24 g", 14, y + 2, 140, 43, nom);
				return { a: new Texte(p, "t26 d", 140, y + 2, 90, 43), b: new Texte(p, "t26 gras d", 236, y + 2, 98, 43) };
			});

			/* masses et centrages */
			const m = carte(r, 752, 76, 468, 508), X = [124, 208, 290, 376], L = [80, 80, 80, 76];
			this.unite = new Texte(m, "t26 leg g", 16, 8, 130, 36);
			this.avantTitre = new Texte(m, "t24 leg d", X[0], 10, L[0], 32);
			["New", "Limit", "C.G. %"].forEach((t, i) => etiquette(m, "t24 leg d", X[i + 1], 10, L[i + 1], 32, t));
			this.lignes = [["Ramp", "", MASSES.roulage], ["Takeoff", "p-decollage", MASSES.decollage], ["Landing", "p-atterrissage", MASSES.atterrissage], ["Zero fuel", "p-sans", MASSES.sansCarburant]].map((q, i) => {
				const y = 46 + i * 40;
				boite(m, "filet", 14, y, 438, 2);
				if (q[1]) { boite(m, "pastille " + q[1], 14, y + 13, 16, 16); }
				etiquette(m, "t24 g", 38, y + 2, 110, 38, q[0]);
				const t = X.map((x, k) => new Texte(m, (k === 1 ? "t26 gras" : "t26") + " d", x, y + 2, L[k], 38));
				return { max: q[2], t: t };
			});
			this.env = new Enveloppe(m, 16, 218, 434, 276, 464, 504, false);
			this.pSans = this.env.point("point-vide", 8); this.pAtt = this.env.point("point-att", 9); this.pDec = this.env.point("point", 10);

			this.avis = [];
			for (let i = 0; i < LIGNES_AVIS; i++) { this.avis.push(new Texte(r, "t24 g", 8, 592 + i * 28, 1070, 28)); }
			this.suite = new Bouton(r, 1084, 720, 136, 60, "charge-suite", "More", () => { this.debut += LIGNES_AVIS; this.cle = ""; this.maj(T.V, 0); }, "", "t26");
			this.suiteVu = new Vu(this.suite.e, false);
			/* a droite de x = 576 : la page Weight, dessous, n'y a aucun bouton ; un double appui sur Cancel ne vide pas un siege */
			this.etat = new Texte(r, "t28 gras c", 0, 792, 574, 72);
			this.bAnnuler = new Bouton(r, 584, 792, 226, 72, "charge-annuler", "Cancel", () => T.fermerPanneau());
			this.bConfirmer = new Bouton(r, 820, 792, 400, 72, "charge-confirmer", "Confirm", () => this.confirmer(), "danger");
		}
		ouvrir() { this.jeton++; this.cle = ""; this.debut = 0; this.ecarts = []; this.verifie = false; this.maj(this.T.V, 0); }
		actif(cle) { const m = this.T.charge.mode; return cle === "etape" || (cle === "gallons" ? m !== CHARGE : m !== CARBURANT); }
		/* accord : le pilote a deja dit oui a la question */
		confirmer(accord) {
			const T = this.T, C = T.charge, r = refusSol(T.V) || C.manque();
			if (this.verifie) { return; }
			if (r) { T.dire(r, "refus"); return; }
			if (moteurTourne(T.V) && accord !== true) { T.confirmer("Engine running: load anyway?", "The propeller is turning.\nShut the engine down first if you can.", () => this.confirmer(true)); return; }
			const P = C.proposer(T.V), postes = C.mode === CARBURANT ? null : P.postes, gallons = C.mode === CHARGE ? null : P.gallons;
			/* le panneau peut etre ferme, ou rouvert, avant la reponse : le resultat est dit quand meme */
			const jeton = this.jeton;
			this.verifie = true;
			this.cle = "";
			T.ecrireCharge(postes, gallons, ecarts => {
				if (jeton !== this.jeton || !T.panneauOuvert) { T.dire(ecarts.length ? "The simulator did not take every value." : "Loaded and checked.", ecarts.length ? "refus" : "bon"); return; }
				this.verifie = false;
				this.ecarts = ecarts;
				this.debut = 0;
				this.cle = "";
				if (ecarts.length) { T.dire("The simulator did not take every value.", "refus"); return; }
				T.dire(["Payload loaded and checked.", "Fuel loaded and checked.", "Payload and fuel loaded and checked."][C.mode], "bon");
				T.fermerPanneau();
			});
			this.maj(T.V, 0);
		}
		maj(V, n) {
			if (n % 2) { return; }
			const T = this.T, C = T.charge, v = C.v, refus = refusSol(V), tourne = moteurTourne(V), manque = C.manque(), ecartG = C.mode === CHARGE ? Math.abs(V.gauche - V.droite) : 0;      /* le carburant deja a bord reste comme il est */
			const cle = [C.source, C.mode, JSON.stringify(v), [1, 2, 3, 4, 5, 6, 7, 8].map(i => Math.round(V["s" + i])).join(), Math.round(V.gauche), Math.round(V.droite), Math.round(V.masse / 5), refus, tourne, this.verifie, this.ecarts.length, this.debut].join("/");
			if (cle === this.cle) { return; }
			this.cle = cle;
			const plan = C.source === "plan", P = C.proposer(V), R = P.R, ici = chargement(V);
			this.titre.mettre(plan ? "Load from SimBrief plan" : "Smart loading");
			this.modes.mettre(C.mode);
			for (const k in SAISIES) {
				const d = SAISIES[k], u = d.unite(), actif = this.actif(k);
				this.s[k].v.mettre(v[k] === null ? "not given" : k === "copilote" && !v[k] ? "none" : milliers(v[k] * d.k()) + (u ? " " + u : ""), !actif ? "gris" : v[k] === null ? "ambre" : "blanc");
				this.s[k].etat.mettre(actif ? "" : "gris");
			}
			P.postes.concat(P.gallons.map(g => Math.max(0, g - INUTILISABLE))).forEach((x, i) => {
				const l = this.postes[i], a = i < 8 ? V["s" + (i + 1)] : i === 8 ? V.gauche : V.droite, f = i < 8 ? w => w < 0.5 ? "0" : masse(w) : volume, ecrit = i < 8 ? C.mode !== CARBURANT : C.mode !== CHARGE;
				l.a.mettre(f(a), "leg");
				l.b.mettre(ecrit ? f(x) : "kept", !ecrit ? "gris" : f(a) !== f(x) ? "cyan" : "blanc");
			});
			this.unite.mettre("Weight, " + uniteMasse());
			this.avantTitre.mettre(plan ? "Plan" : "Now");
			const p = C.plan, avant = plan ? [p.masses.sans !== null && p.carburant.bloc !== null ? p.masses.sans + p.carburant.bloc : null, p.masses.decollage, p.masses.atterrissage, p.masses.sans] : [ici.total, null, null, ici.sans];
			/* hors : le centrage peut sortir du domaine en vol seulement, entre deux des quatre lignes */
			let depasse = R.hors || ecartG > ECART_MAX;
			[R.roulage, R.decollage, R.atterrissage, R.sans].forEach((q, i) => {
				const l = this.lignes[i], w = i === 0 && q.total > 7394 ? q.total - 35 : q.total, hors = q.cg < interpoler(CENTRAGE_AVANT, w) - 1e-6 || q.cg > interpoler(CENTRAGE_ARRIERE, w) + 1e-6;
				depasse = depasse || hors || q.total > l.max + 1e-6;
				l.t[0].mettre(avant[i] === null ? RIEN : milliers(nMasse(avant[i])), "leg");
				l.t[1].mettre(milliers(nMasse(q.total)), q.total > l.max + 1e-6 ? "rouge" : "blanc");
				l.t[2].mettre(milliers(nMasse(l.max)), "leg");
				l.t[3].mettre(dec(q.cg, 1), hors ? "rouge" : "blanc");
			});
			this.env.placer(this.pDec, R.decollage.cg, R.decollage.total); this.env.placer(this.pAtt, R.atterrissage.cg, R.atterrissage.total); this.env.placer(this.pSans, R.sans.cg, R.sans.total);
			this.env.trajet([[R.decollage.cg, R.decollage.total], [R.atterrissage.cg, R.atterrissage.total], [R.sans.cg, R.sans.total]]);
			this.pDec.etat.mettre(depasse ? "hors" : "bon");

			/* refus et moteur d'abord, puis ce qui ne va pas, puis ce qui a ete fait ; rien n'est coupe : le bouton More montre la suite */
			const A = [];
			if (refus) { A.push([refus, "rouge"]); }
			this.ecarts.forEach(t => A.push(["Not taken by the simulator: " + t, "rouge"]));
			if (manque) { A.push([manque, "ambre"]); }
			if (tourne) { A.push(["Engine running: loading not recommended", "ambre"]); }
			if (ecartG > ECART_MAX) { A.push(["Fuel imbalance: " + volume(ecartG) + " between tanks, " + volume(ECART_MAX) + " at most", "ambre"]); }
			R.alertes.forEach(t => A.push([t, "ambre"]));
			if (!R.alertes.length && !depasse && !manque) { A.push(["Within all manual limits.", "vert"]); }
			if (plan && autreAvion(p.type)) { A.push([autreAvion(p.type) + ": check every figure", "ambre"]); }
			if (plan && C.mode !== CARBURANT && !(P.postes[1] > 0)) { A.push(["Copilot seat left free: SimBrief counts passengers only", "leg"]); }
			if (plan && C.mode !== CARBURANT && C.compte) { A.push(["The plan counts " + p.passagers + " people: the pilot is one of them", "leg"]); }
			if (C.sansPilote && C.mode !== CARBURANT && v.pilote === PILOTE_DEFAUT) { A.push(["Pilot seat empty now: " + masse(PILOTE_DEFAUT) + " proposed", "leg"]); }
			if (C.moyenne && C.mode !== CARBURANT && v.massePassager === C.moyenne) { A.push(["Seat weights differ: average used, same total", "leg"]); }
			if (plan && C.mode !== CARBURANT && C.fret && v.bagages === C.bagagesPlan) { A.push(["Baggage includes " + masse(C.fret) + " of freight", "leg"]); }
			R.notes.filter(t => C.mode !== CHARGE || !/^Fuel: /.test(t)).forEach(t => A.push([t, "leg"]));
			if (this.debut >= A.length) { this.debut = 0; }
			this.avis.forEach((l, i) => { const x = A[this.debut + i]; l.mettre(x ? x[0] : "", x ? x[1] : ""); });
			this.suiteVu.mettre(A.length > LIGNES_AVIS);
			this.etat.mettre(this.verifie ? "Checking..." : manque ? "Values missing" : depasse ? "Outside manual limits" : "", this.verifie ? "cyan" : "ambre");
			this.bConfirmer.etat.mettre(refus || manque || this.verifie ? "gris" : "");
		}
	}

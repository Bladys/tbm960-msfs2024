	/* ============================== 10. Pages : zone de 1220 x 864 points ============================== */

	const ETATS_FADEC = ["NOT POWERED", "BUILT-IN TEST", "READY, ENGINE OFF", "ENGINE START", "ENGINE RUNNING", "START ABORTED", "ENGINE SHUTDOWN", "MANUAL DRY MOTORING"];
	const COULEURS_FADEC = ["gris", "cyan", "blanc", "cyan", "vert", "ambre", "blanc", "cyan"];
	const CAUSES = ["none", "no light-up within 13 s", "Ng not increasing", "ITT above 945 \u00b0C", "aborted by the pilot", "starter over 80 s"];
	const etatFadec = V => borner(Math.round(V.fadec), 0, 7);

	/* ---------- 1. Accueil ---------- */
	class PageAccueil {
		constructor(r, T) {
			this.T = T;
			const c = carte(r, 0, 0, 760, 864), K = 0.56, X = 380, Y = 92;
			this.situation = new Texte(c, "t28 gras g", 20, 12, 330, 40);
			this.moteur = new Texte(c, "t28 gras d", 400, 12, 340, 40);
			const s = dessin(c, 0, 0, 760, 700), S = SILHOUETTE, p = (nom, classe, miroir) => forme(s, "path", classe, { d: contour(S[nom], K, X, Y, miroir) });
			const px = x => X + K * x, py = y => Y + K * y;
			/* roues : sous les ailes et sous le nez, visibles train sorti */
			this.roues = [[-194, 409, "trainG"], [194, 409, "trainD"], [0, 117, "trainAv"]].map(q => ({ cle: q[2], x: q[0], y: q[1] }));
			p("aile_g", "aile"); p("aile_d", "aile");
			/* carburant dans les ailes : bande de 0,90 a 5,00 m de l'axe */
			[-1, 1].forEach(m => forme(s, "path", "gouverne", { d: "M" + px(m * 90) + " " + py(330) + "L" + px(m * 500) + " " + py(345) + "L" + px(m * 500) + " " + py(400) + "L" + px(m * 90) + " " + py(415) + "Z" }));
			this.carburant = [-1, 1].map(m => ({ m: m, d: new Attribut(forme(s, "path", "carburant", { d: "M0 0" }), "d"), e: null }));
			this.volets = ["volet_g", "volet_d"].map(n => new Etat(p(n, "volet")));
			p("aileron_g", "gouverne"); p("aileron_d", "gouverne");
			p("fuselage", "corps");
			p("prof_g", "gouverne"); p("prof_d", "gouverne"); p("derive", "gouverne");
			const glace = "M4 246L25 248L48 253L58 260L62 268L63 280L61 290L64 292L66 298L64 367L57 367L52 340L54 328L39 326L36 320L24 313L4 310Z";
			forme(s, "path", "glace", { d: contour(glace, K, X, Y) });
			forme(s, "path", "glace", { d: contour(glace, K, X, Y, -1) });
			p("cone", "cone");
			this.helice = new Etat(forme(s, "rect", "disque", { x: px(-115), y: py(-14), width: 230 * K, height: 6, rx: 3 }));
			this.roues.forEach(q => {
				q.e = forme(s, "rect", "roue", { x: px(q.x) - 7, y: py(q.y) - 13, width: 14, height: 26, rx: 5 });
				q.etat = new Etat(q.e);
				q.vu = new Vu(q.e, false);
				q.cale = [-1, 1].map(m => new Vu(forme(s, "path", "cale", { d: "M" + (px(q.x) - 14) + " " + (py(q.y) + m * 17) + "h28v" + m * 8 + "h-28Z" }), false));
			});
			/* ouvertures : [cle, cote, debut, fin, saillie en cm] */
			this.ouvertures = [["cabine", -1, 497, 611, 105], ["pilote", -1, 287, 372, 60], ["coffre", -1, 192, 232, 40], ["issue", 1, 435, 492, 34]].map(q => {
				const e = forme(s, "rect", "ouverture", { x: 0, y: py(q[2]), width: 5, height: (q[3] - q[2]) * K, rx: 2 });
				return { cle: q[0], cote: q[1], saillie: q[4] * K, e: e, etat: new Etat(e), l: new Attribut(e, "width"), x: new Attribut(e, "x"), bord: px(q[1] * (q[0] === "issue" ? 67 : 64)) };
			});
			/* legendes : nom, valeur, trait vers l'avion */
			/* long : largeur du nom ecrit, d'ou part le trait */
			const legende = (cle, nom, y, cote, long, tx, ty) => {
				const x = cote === "g" ? 20 : 520;
				etiquette(c, "t24 leg " + cote, x, y, 220, 28, nom);
				this[cle] = new Texte(c, "t26 gras " + cote, x, y + 27, 220, 32);
				if (tx !== undefined) { forme(s, "path", "renvoi", { d: "M" + (cote === "g" ? 32 + long : 728 - long) + " " + (y + 16) + "L" + tx + " " + ty }); }
			};
			legende("tParc", "Ground power unit", 62, "g");
			legende("tCoffre", "FWD baggage", 124, "g", 139, px(-66), py(212));
			legende("tPilote", "Pilot door", 186, "g", 103, px(-66), py(318));
			legende("tCabine", "Cabin door", 400, "g", 114, px(-70), py(554));
			legende("tTrain", "Landing gear", 470, "g");
			legende("tCapots", "Engine cowls", 62, "d", 135, px(56), py(48));
			legende("tCales", "Wheel chocks", 124, "d");
			legende("tFrein", "Parking brake", 186, "d");
			legende("tIssue", "Emergency exit", 400, "d", 159, px(70), py(470));
			legende("tVolets", "Flaps", 470, "d");
			/* groupe de parc : dessine apres les traits, qu'il cache */
			this.chariot = forme(s, "g", "chariot", {});
			forme(this.chariot, "rect", "chariot-corps", { x: px(-285), y: py(70), width: 170 * K, height: 130 * K, rx: 6 });
			trait(this.chariot, px(-262), py(100), px(-138), py(100), "s-fin", 3);
			trait(this.chariot, px(-262), py(120), px(-138), py(120), "s-fin", 3);
			this.chariotVu = new Vu(this.chariot, false);
			this.chariotPlace = new Attribut(this.chariot, "transform");
			this.cable = forme(s, "path", "cable", { d: "M" + px(-115) + " " + py(135) + "C" + px(-92) + " " + py(135) + " " + px(-88) + " " + py(176) + " " + px(-60) + " " + py(176) });
			this.cableVu = new Vu(this.cable, false);
			this.quantite = [-1, 1].map(m => new Texte(c, "t26 gras c ombre", px(m * 355) - 70, py(372) - 17, 140, 34));
			/* bandeau du bas */
			const tuile = (i, nom) => {
				const x = 16 + i * 184, t = boite(c, "tuile", x, 716, 176, 132);
				etiquette(t, "t24 leg c", 0, 12, 174, 30, nom);
				return [new Texte(t, "t36 gras c", 0, 44, 174, 44), new Texte(t, "t24 leg c", 0, 90, 174, 30)];
			};
			this.tCarburant = tuile(0, "Usable fuel");
			this.tAutonomie = tuile(1, "Endurance");
			this.tMasse = tuile(2, "Weight");
			this.tHuile = tuile(3, "Oil");

			const a = carte(r, 776, 0, 444, 556, "Alerts and messages");
			this.alarmesVide = new Texte(a, "t28 gras c", 0, 236, 442, 40, "No alerts");
			this.lignes = [0, 1, 2, 3, 4, 5].map(i => {
				const e = boite(a, "alarme", 14, 54 + i * 82, 414, 76), l = { e: e, etat: new Etat(e), vu: new Vu(e, false) };
				l.t = new Texte(e, "t28 gras g", 18, 4, 390, 36);
				l.s = new Texte(e, "t24 g", 18, 38, 392, 32);
				return l;
			});

			const b = carte(r, 776, 572, 444, 292, "Shortcuts");
			const bouton = (i, cle) => {
				const g = AU_SOL[cle];
				return { g: g, b: new Bouton(b, 12 + (i % 2) * 211, 54 + Math.floor(i / 2) * 76, 205, 68, "accueil-" + cle, "", () => T.commander(cle), "", "t26") };
			};
			this.boutons = [bouton(0, "cabine"), bouton(1, "pilote"), bouton(2, "cales"), bouton(3, "parc")];
			new Bouton(b, 12, 54 + 2 * 76, 205, 68, "accueil-moteur", "Engine", () => T.ouvrir(PAGE.moteur), "", "t26");
			new Bouton(b, 223, 54 + 2 * 76, 205, 68, "accueil-perfs", "Performance", () => T.ouvrir(PAGE.perfs), "", "t26");
		}
		maj(V, n) {
			if (n % 2) { return; }
			const vol = V.sol < 0.5, e = etatFadec(V);
			this.situation.mettre(vol ? "IN FLIGHT" : V.vsol > 0.5 ? "ON GROUND, TAXIING" : "ON GROUND, STOPPED", vol ? "cyan" : "blanc");
			this.moteur.mettre(V.feu > 0.5 ? (e === 3 ? "ENGINE START" : "ENGINE RUNNING") : "ENGINE OFF", V.feu > 0.5 ? (e === 3 ? "cyan" : "vert") : vol ? "rouge" : "blanc");
			this.helice.mettre(moteurTourne(V) ? "tourne" : "arret");
			this.ouvertures.forEach(o => {
				const x = AU_SOL[o.cle].pos(V), l = 5 + x * o.saillie;
				o.l.mettre(l.toFixed(0));
				o.x.mettre((o.cote < 0 ? o.bord - l : o.bord).toFixed(0));
				o.etat.mettre(x > 0.01 ? "ouvert" : "ferme");
			});
			const po = (t, cle) => { const g = AU_SOL[cle], x = g.pos(V); t.mettre(x > 0.995 ? g.mots[1] : x < 0.005 ? g.mots[0] : Math.round(100 * x) + "%", x > 0.005 ? "ambre" : "blanc"); };
			po(this.tCabine, "cabine"); po(this.tPilote, "pilote"); po(this.tCoffre, "coffre"); po(this.tIssue, "issue");
			const g = AU_SOL.capotG.pos(V), d = AU_SOL.capotD.pos(V);
			this.tCapots.mettre(g > 0.01 && d > 0.01 ? "OPEN" : g > 0.01 ? "LEFT OPEN" : d > 0.01 ? "RIGHT OPEN" : "CLOSED", g > 0.01 || d > 0.01 ? "ambre" : "blanc");
			const cales = V.cales > 0.5 && !vol;
			this.tCales.mettre(cales ? "IN PLACE" : "REMOVED", cales ? "ambre" : "blanc");
			this.tFrein.mettre(V.freinParc > 0.5 ? "SET" : "RELEASED", V.freinParc > 0.5 ? "cyan" : "blanc");
			const ap = part(V.gpuApproche), ca = part(V.gpuCable), sous = V.parc > 0.5;
			this.tParc.mettre(sous ? "POWER ON" : ca > 0.995 ? "CONNECTED" : ap > 0.005 ? (V.gpuDemande > 0.5 ? "ARRIVING" : "LEAVING") : "NOT CONNECTED", sous ? "cyan" : ap > 0.005 ? "ambre" : "blanc");
			this.chariotVu.mettre(ap > 0.005);
			this.chariotPlace.mettre("translate(" + Math.round(-36 * (1 - ap)) + " 0)");
			this.cableVu.mettre(ca > 0.5);
			this.roues.forEach(q => { const x = part(V[q.cle]); q.vu.mettre(x > 0.01); q.etat.mettre(x > 0.99 ? "sorti" : "transit"); q.cale.forEach(k => k.mettre(cales)); });
			const sorti = V.trainAv > 0.99 && V.trainG > 0.99 && V.trainD > 0.99, rentre = V.trainAv < 0.01 && V.trainG < 0.01 && V.trainD < 0.01;
			this.tTrain.mettre(sorti ? "DOWN" : rentre ? "UP" : "IN TRANSIT", sorti ? "vert" : rentre ? "blanc" : "ambre");
			const i = borner(Math.round(V.volets), 0, 2);
			this.tVolets.mettre(NOMS_VOLETS[i] + "  " + Math.round(V.voletsAngle) + "\u00b0", i ? "cyan" : "blanc");
			this.volets.forEach(v => v.mettre(V.voletsAngle > 20 ? "ldg" : V.voletsAngle > 2 ? "to" : "up"));
			const K = 0.56, X = 380, Y = 92, ecartFort = Math.abs(V.gauche - V.droite) > ECART_MAX;
			[V.gauche, V.droite].forEach((q, k) => {
				const c = this.carburant[k], f = borner(q / RESERVOIR, 0, 1), x = 90 + 410 * f, a = 330 + 15 * f, b = 415 - 15 * f, m = c.m;
				c.d.mettre("M" + (X + K * m * 90).toFixed(0) + " " + (Y + K * 330).toFixed(0) + "L" + (X + K * m * x).toFixed(0) + " " + (Y + K * a).toFixed(0) + "L" + (X + K * m * x).toFixed(0) + " " + (Y + K * b).toFixed(0) + "L" + (X + K * m * 90).toFixed(0) + " " + (Y + K * 415).toFixed(0) + "Z");
				this.quantite[k].mettre(volume(q), "blanc");
			});
			const total = V.gauche + V.droite, a = autonomie(V);
			this.tCarburant[0].mettre(volume(total), ecartFort || Math.min(V.gauche, V.droite) <= CARBURANT_BAS ? "ambre" : "blanc");
			this.tCarburant[1].mettre("L/R diff. " + volume(Math.abs(V.gauche - V.droite)));
			this.tAutonomie[0].mettre(heures(a), a >= 0 && a < 0.75 ? "ambre" : "blanc");
			this.tAutonomie[1].mettre(a >= 0 ? milliers(nVolume(V.debit)) + (litres() ? " L/h" : " GPH") : "engine off");
			const maxi = V.sol > 0.5 ? MASSES.roulage : MASSES.decollage;      /* meme limite que la page Masse */
			this.tMasse[0].mettre(masse(V.masse), V.masse > maxi ? "ambre" : "blanc");
			this.tMasse[1].mettre("max " + masse(maxi));
			this.tHuile[0].mettre(V.uHuile <= 1.05 ? "OK" : "-" + huile(V.uHuile), V.uHuile > 3 ? "rouge" : V.uHuile > 1.05 ? "ambre" : "vert");
			this.tHuile[1].mettre(V.uHuile <= 1.05 ? "level normal" : "add oil");

			const L = this.T.alarmes, trop = L.length > 6;
			this.lignes.forEach((l, k) => {
				const x = L[k];
				l.vu.mettre(!!x);
				if (!x) { return; }
				if (trop && k === 5) { l.etat.mettre("1"); l.t.mettre("AND " + (L.length - 5) + " MORE"); const al = L.slice(5).filter(a => a.n >= 2).length, me = L.length - 5 - al; l.s.mettre((al ? al + (al > 1 ? " alerts" : " alert") : "") + (al && me ? " and " : "") + (me ? me + (me > 1 ? " messages" : " message") : "")); return; }
				l.etat.mettre(String(x.n)); l.t.mettre(x.t); l.s.mettre(x.s);
			});
			this.alarmesVide.mettre(L.length ? "" : "No alerts", "vert");
			const court = g => g === AU_SOL.cales ? "chocks" : g === AU_SOL.parc ? "GPU" : g.nom.toLowerCase();
			this.boutons.forEach(q => { const oui = this.T.ouvert(q.g), refus = q.g.refus(V, !oui); q.b.mettre((oui ? q.g.fermer : q.g.ouvrir) + " " + court(q.g), refus ? "gris" : ""); });
		}
	}
	PageAccueil.cles = ["b0", "b1", "b2", "b3", "debit", "masse", "p4", "freinParc", "gpuDemande", "gpuApproche", "gpuCable", "capotGPos", "capotDPos", "bouchon", "volets", "voletsAngle", "trainAv", "trainG", "trainD"];

	/* ---------- 3. Moteur et FADEC ---------- */
	/* couleur de chaque valeur, avec les durees admises, comptees par les systemes [O 2.4 et 2.8] */
	function couleursMoteur(V) {
		const depart = etatFadec(V) === 3 || V.ng < 50, tourne = V.feu > 0.5 && V.ng > 50, q = {};
		q.couple = V.couple > 118 || V.trq103 >= 20 ? "rouge" : V.couple > 103 ? "ambre" : V.couple > 1 ? "vert" : "blanc";
		q.itt = depart ? (V.itt > 1000 || V.itt900 >= 5 || V.itt850 >= 20 ? "rouge" : V.itt > 850 ? "ambre" : V.itt >= 400 ? "vert" : "blanc") : (V.itt > 900 || V.itt850 >= 20 ? "rouge" : V.itt > 850 ? "ambre" : V.itt >= 400 ? "vert" : "blanc");
		q.ng = V.ng > 104.3 || V.ng104 >= 20 ? "rouge" : V.ng > 104 ? "ambre" : V.ng >= 90 ? "vert" : "blanc";
		q.regime = V.regime >= 2100 || V.np2030 >= 20 ? "rouge" : V.regime > 2030 ? "ambre" : V.regime >= 1905 && V.regime <= 1955 ? "vert" : "blanc";
		q.huileP = V.casHuileP > 2.5 ? "rouge" : !tourne ? "blanc" : V.huileP < 40 || V.huileP > 175 ? "rouge" : V.huileP < 100 || V.huileP > 135 ? "ambre" : "vert";
		q.huileT = V.casHuileT > 2.5 || V.huileT > 110 ? "rouge" : V.huileT > 104 || (tourne && V.huileT < 15) ? "ambre" : tourne ? "vert" : "blanc";
		return q;
	}
	LECTURES.trq103 = [PRE + "TRQ_T103", "number", 5];
	LECTURES.itt850 = [PRE + "ITT_T850", "number", 5];
	LECTURES.itt900 = [PRE + "ITT_T900", "number", 5];
	LECTURES.ng104 = [PRE + "NG_T104", "number", 5];
	LECTURES.np2030 = [PRE + "NP_T2030", "number", 5];

	class PageMoteur {
		constructor(r, T) {
			this.T = T;
			const jauge = (x, y, l, h, nom, unite, plages, grand) => {
				const c = carte(r, x, y, l, h, nom);
				etiquette(c, "t26 leg d", 20, 10, l - 42, 36, unite);
				return { v: new Texte(c, (grand ? "t72" : "t48") + " gras c", 0, grand ? 48 : 42, l - 2, grand ? 80 : 54), r: new Reglette(c, 22, h - 50, l - 46, plages) };
			};
			this.j = {
				couple: jauge(0, 0, 293, 190, "Torque", "%", JAUGES.couple, true), itt: jauge(309, 0, 293, 190, "ITT", "\u00b0C", JAUGES.itt, true),
				ng: jauge(618, 0, 293, 190, "Ng", "%", JAUGES.ng, true), regime: jauge(927, 0, 293, 190, "Np", "RPM", JAUGES.helice, true),
				huileP: jauge(0, 206, 293, 154, "Oil pressure", "psi", JAUGES.huileP), huileT: jauge(309, 206, 293, 154, "Oil temperature", "\u00b0C", JAUGES.huileT), debit: jauge(618, 206, 293, 154, "Fuel flow", "", JAUGES.debit)
			};
			this.debitUnite = new Texte(this.j.debit.v.e.parentNode, "t26 leg d", 20, 10, 251, 36);
			const p = carte(r, 927, 206, 293, 154, "Protections");
			this.prot = [["protTrq", "Torque"], ["protNg", "Ng"], ["protNp", "Np"], ["protPas", "Reverse"]].map((q, i) => ({ cle: q[0], e: new Etat(etiquette(p, "puce t24 gras c", 16 + (i % 2) * 132, 50 + Math.floor(i / 2) * 48, 126, 42, q[1])) }));

			const f = carte(r, 0, 376, 748, 488, "FADEC");
			this.etat = new Texte(f, "t40 gras g", 20, 48, 700, 52);
			this.voie = new Texte(f, "t26 gras d", 380, 10, 346, 36);
			this.passe = new Texte(f, "t24 leg g", 20, 102, 300, 30);
			/* chronologie : quatre etapes et le trait qui avance */
			this.rail = boite(f, "rail", 96, 148, 552, 6);
			this.fil = boite(this.rail, "plein rougeRay", 0, 0, 552, 6);
			this.filT = "";
			this.etapes = ["Starter", "Light-up", "Unfeathering", "Idle"].map((nom, i) => {
				const x = 96 + i * 184, e = boite(f, "etape", x - 15, 136, 30, 30);
				etiquette(f, "t24 c leg", x - 98, 176, 196, 32, nom);
				const t = new Texte(f, "t32 gras c", x - 80, 208, 160, 42);
				etiquette(f, "t24 c leg", x - 98, 250, 196, 30, i ? "typical " + REPERES_DEMARRAGE[i] + " s" : "start");
				return { e: new Etat(e), t: t };
			});
			boite(f, "filet", 20, 296, 706, 2);
			const ligne = (i, nom) => { etiquette(f, "t26 leg g", 20, 306 + i * 44, 360, 44, nom); return new Texte(f, "t28 gras d", 330, 306 + i * 44, 396, 44); };
			this.sequences = ligne(0, "Consecutive start attempts");
			this.attente = ligne(1, "Next start");
			this.cause = ligne(2, "Last abort");
			this.ventil = ligne(3, "Dry motoring");

			const d = carte(r, 764, 376, 456, 488, "Exceedances");
			this.nb = new Texte(d, "t26 gras d", 240, 10, 194, 36);
			etiquette(d, "t24 leg d", 150, 50, 170, 30, "peak");
			etiquette(d, "t24 leg d", 324, 50, 110, 30, "duration");
			this.dep = [["Torque", "depTrq", v => dec(v, 0) + "%"], ["Ng", "depNg", v => dec(v, 1) + "%"], ["ITT", "depItt", v => milliers(v) + " \u00b0C"], ["Np", "depNp", v => milliers(v) + " RPM"], ["Airspeed", "depVmo", v => dec(v, 0) + " KIAS"]].map((q, i) => {
				const y = 86 + i * 62;
				boite(d, "filet", 20, y, 414, 2);
				etiquette(d, "t28 g", 20, y + 6, 140, 52, q[0]);
				return { cle: q[1], f: q[2], m: new Texte(d, "t28 gras d", 130, y + 6, 190, 52), s: new Texte(d, "t28 gras d", 324, y + 6, 110, 52) };
			});
			new Bouton(d, 16, 408, 420, 64, "moteur-entretien", "Go to Service page", () => T.ouvrir(PAGE.entretien));
		}
		maj(V, n) {
			const q = couleursMoteur(V), j = this.j, S = this.T;
			j.couple.v.mettre(dec(V.couple, 0), q.couple); j.couple.r.maj(V.couple);
			j.itt.v.mettre(milliers(V.itt), q.itt); j.itt.r.maj(V.itt);
			j.ng.v.mettre(dec(V.ng, 1), q.ng); j.ng.r.maj(V.ng);
			j.regime.v.mettre(milliers(5 * Math.round(V.regime / 5)), q.regime); j.regime.r.maj(V.regime);
			/* moteur arrete : les temps sont ceux du dernier demarrage, en gris, et rien n'est allume */
			const D = S.demarrage, e = etatFadec(V), tourne = D.actif, ancien = !tourne && V.feu < 0.5;
			if (tourne || n % 5 === 0) {
				const faits = ancien ? 0 : D.t.filter(x => x !== null).length;
				this.passe.mettre(ancien && D.t[0] !== null ? "Last start" : "");
				this.etapes.forEach((k, i) => {
					const t = D.t[i];
					k.e.mettre(t !== null && !ancien ? "fait" : tourne && i === faits ? "encours" : "attend");
					k.t.mettre(t === null ? (tourne && i === faits ? dec(V.demT, 0) + " s" : "-") : dec(t, 1) + " s", t !== null ? (ancien ? "gris" : "blanc") : tourne && i === faits ? "cyan" : "gris");
				});
				let av = Math.max(0, faits - 1) / 3;
				if (tourne && faits > 0 && faits < 4) { av += borner((V.demT - D.t[faits - 1]) / (REPERES_DEMARRAGE[faits] - REPERES_DEMARRAGE[faits - 1]), 0, 0.95) / 3; }
				const s = "scale(" + (Math.round(av * 200) / 200) + ",1)";
				if (s !== this.filT) { this.filT = s; this.fil.style.transform = s; }
			}
			if (n % 2) { return; }
			j.huileP.v.mettre(dec(V.huileP, 0), q.huileP); j.huileP.r.maj(V.huileP);
			j.huileT.v.mettre(dec(V.huileT, 0), q.huileT); j.huileT.r.maj(V.huileT);
			j.debit.v.mettre(milliers(nVolume(V.debit)), "blanc"); j.debit.r.maj(V.debit);
			this.debitUnite.mettre(litres() ? "L/h" : "GPH");
			this.prot.forEach(k => k.e.mettre(V[k.cle] > 0.5 ? "actif" : "repos"));
			this.etat.mettre(ETATS_FADEC[e], COULEURS_FADEC[e]);
			this.voie.mettre(e === 0 ? "" : V.voie > 1.5 ? "Channel B in control" : "Channel A in control", "blanc");
			this.sequences.mettre(Math.round(V.demNb) + "", V.demNb >= 3 ? "ambre" : "blanc");
			const enMarche = V.feu > 0.5;
			this.attente.mettre(enMarche ? "engine running" : V.attente > 0.5 ? "wait " + chrono(V.attente) : e === 0 ? "not powered" : "allowed", enMarche || e === 0 ? "blanc" : V.attente > 0.5 ? "ambre" : "vert");
			const c = borner(Math.round(V.cause), 0, 5);
			this.cause.mettre(CAUSES[c], c ? "ambre" : "blanc");
			this.ventil.mettre(V.ventil > 0.5 ? Math.ceil(V.ventil) + " s left" : "off", V.ventil > 0.5 ? "cyan" : "blanc");
			const nb = Math.round(V.depNb);
			this.nb.mettre(nb ? nb + " recorded" : "none", nb ? "ambre" : "vert");
			this.dep.forEach(k => { const m = V[k.cle + "Max"], s = V[k.cle + "S"], oui = m > 0; k.m.mettre(oui ? k.f(m) : "-", oui ? "ambre" : "gris"); k.s.mettre(oui ? (s < 100 ? dec(s, 0) + " s" : chrono(s)) : "-", oui ? "ambre" : "gris"); });
		}
	}
	PageMoteur.cles = ["couple", "huileP", "huileT", "debit", "voie", "cause", "demNb", "ventil", "protNg", "protTrq", "protNp", "protPas", "trq103", "itt850", "itt900", "ng104", "np2030", "depNb", "depTrqMax", "depTrqS", "depNgMax", "depNgS", "depIttMax", "depIttS", "depNpMax", "depNpS", "depVmoMax", "depVmoS"];

	/* ---------- 4. Carburant et masse ---------- */
	class PageMasse {
		constructor(r, T) {
			this.T = T;
			this.choix = 0;
			/* carburant */
			const c = carte(r, 0, 0, 560, 250, "Usable fuel");
			this.cuves = [["Left", 20], ["Right", 384]].map(q => {
				etiquette(c, "t24 leg c", q[1], 46, 154, 30, q[0]);
				const e = boite(c, "cuve", q[1], 78, 154, 100), p = boite(e, "plein", 0, 0, 150, 96);
				return { p: p, etat: new Etat(p), t: "", v: new Texte(e, "t36 gras c ombre", 0, 26, 150, 44) };
			});
			this.total = new Texte(c, "t48 gras c", 176, 74, 206, 56);
			this.ecart = new Texte(c, "t26 c", 176, 132, 206, 34);
			this.bas = [0, 1].map(i => { etiquette(c, "t26 leg g", 20 + i * 280, 194, 140, 40, ["Endurance", "Fuel flow"][i]); return new Texte(c, "t28 gras d", 110 + i * 280, 194, 148, 40); });

			/* chargement : sieges et soutes */
			const s = carte(r, 0, 266, 560, 598, "");
			/* titre, ou la raison pour laquelle rien ne se charge ; les boutons sont gris au meme moment */
			this.chargeTitre = new Texte(s, "t26 g", 20, 10, 270, 36);
			this.actions = [new Bouton(s, 296, 6, 244, 60, "masse-repartir", "Smart loading", () => T.charger("avion", TOUT), "", "t26")];
			this.ordre = [7, 0, 1, 2, 3, 4, 5, 6];
			this.places = {};
			this.ordre.forEach(i => {
				const p = POSTES[i], rangee = i === 7 ? 0 : i === 6 ? 4 : 1 + Math.floor(i / 2), large = i >= 6;
				const e = boite(s, "place", large ? 20 : i % 2 ? 288 : 20, 74 + rangee * 67, large ? 520 : 252, 60);
				e.setAttribute("nom", "masse-poste-" + p.n);
				etiquette(e, "t24 leg g", 14, 0, 190, 56, p.nom);
				this.places[i] = { e: new Etat(e), v: new Texte(e, "t28 gras d", large ? 334 : 100, 0, large ? 166 : 136, 56) };
				toucher(e, () => { this.choix = i; this.peindre(); });
			});
			const b = (x, y, l, nom, texte, f) => { const q = new Bouton(s, x, y, l, 68, "masse-" + nom, texte, f); this.actions.push(q); return q; };
			b(20, 420, 120, "moins", "-", () => this.ajouter(-1));
			this.valeur = new Texte(s, "t40 gras c", 146, 420, 268, 68);
			b(420, 420, 120, "plus", "+", () => this.ajouter(1));
			b(20, 504, 168, "vide", "Empty", () => this.fixer(0));
			this.adulte = b(196, 504, 168, "adulte", "", () => this.fixer(this.type()));
			b(372, 504, 168, "maxi", "Max", () => this.fixer(POSTES[this.choix].max));

			/* enveloppe du manuel */
			this.env = new Enveloppe(carte(r, 576, 0, 644, 560, "C.G. envelope, % MAC"), 92, 56, 528, 440, 642, 558, true);
			this.pSans = this.env.point("point-vide", 9);
			this.pTotal = this.env.point("point", 12);

			const t = carte(r, 576, 576, 644, 288);
			/* masses sur une ligne, centrages sur l'autre ; une seule phrase, en grand, quand elle suffit */
			const cadre = boite(t, "verdict", 16, 14, 610, 80);
			this.verdictEtat = new Etat(cadre);
			this.verdict = new Texte(cadre, "t32 gras c", 0, 0, 610, 80);
			this.verdicts = [0, 1].map(i => new Texte(cadre, "t26 gras c", 0, 4 + i * 36, 610, 36));
			const lig = (i, nom) => { const x = 20 + (i % 2) * 314, y = 100 + Math.floor(i / 2) * 45; etiquette(t, "t26 leg g", x, y, 180, 45, nom); return new Texte(t, "t28 gras d", x + 124, y, 168, 45); };
			this.lignes = [lig(0, "Empty weight"), lig(1, "Gross weight"), lig(2, "Payload"), lig(3, "C.G."), lig(6, "Fuel"), lig(7, "Margin"), lig(4, "Zero fuel weight"), lig(5, "Zero fuel C.G.")];
		}
		refus() { return refusSol(this.T.V); }
		/* charge courante du poste choisi : un adulte de 187 lb, ou un sac */
		type() { return this.choix < 6 ? 187 : kg() ? 25 / KILO : 50; }
		fixer(lb) {
			const p = POSTES[this.choix], r = this.refus();
			if (r) { this.T.dire(r, "refus"); return; }
			const w = borner(lb, 0, p.max);
			this.T.lecteur.poser("s" + p.n, w);
			ecrire("PAYLOAD STATION WEIGHT:" + p.n, "pounds", w);
			this.peindre();
			if (lb > p.max + toleranceMasse()) { this.T.dire(p.nom + ": " + masse(p.max) + " max.", "refus"); }
		}
		/* pas de 10 lb ou de 5 kg, sur des valeurs rondes ; 0,05 pas : 99,8 kg, le maximum de la soute arriere, est deja 100 kg, et l'appui suivant le dit */
		ajouter(sens) {
			const p = POSTES[this.choix], u = kg() ? KILO : 1, a = kg() ? 5 : 10, x = this.T.V["s" + p.n] * u;
			this.fixer((sens > 0 ? (Math.floor(x / a + 0.05) + 1) * a : (Math.ceil(x / a - 0.05) - 1) * a) / u);
		}
		peindre() {
			const V = this.T.V;
			this.ordre.forEach(i => { const w = V["s" + (i + 1)], q = this.places[i]; q.e.mettre(i === this.choix ? "choisi" : w > 0.5 ? "charge" : "vide"); q.v.mettre(w > 0.5 ? masse(w) : "empty", w > 0.5 ? "blanc" : "gris"); });
			this.valeur.mettre(masse(V["s" + (this.choix + 1)]), "blanc");
			this.adulte.mettre(this.choix < 6 ? "1 adult" : masse(this.type()));
		}
		maj(V, n) {
			if (n % 2) { return; }
			const C = chargement(V), sol = V.sol > 0.5, E = ecartsLimites(C, sol), ecartG = Math.abs(V.gauche - V.droite), a = autonomie(V), refus = motSol(V);
			this.chargeTitre.mettre(refus || "Payload", refus ? "ambre" : "leg");
			this.actions.forEach(q => q.etat.mettre(refus ? "gris" : ""));
			[V.gauche, V.droite].forEach((q, i) => {
				const c = this.cuves[i], h = Math.round(96 * borner(q / RESERVOIR, 0, 1)), t = "translate3d(0," + (96 - h) + "px,0)";
				if (t !== c.t) { c.t = t; c.p.style.transform = t; }
				c.etat.mettre(q <= CARBURANT_BAS ? "ambre" : "bleu");
				c.v.mettre(volume(q), "blanc");
			});
			this.total.mettre(volume(V.gauche + V.droite), "blanc");
			this.ecart.mettre("L/R diff. " + volume(ecartG), ecartG > ECART_MAX ? "ambre" : "leg");
			this.bas[0].mettre(heures(a), a >= 0 && a < 0.75 ? "ambre" : "blanc");
			this.bas[1].mettre(milliers(nVolume(V.debit)) + (litres() ? " L/h" : " GPH"), "blanc");
			this.peindre();
			this.env.placer(this.pTotal, C.cg, C.total);
			this.env.placer(this.pSans, C.cgSans, C.sans);
			this.env.trajet([[C.cg, C.total], [C.cgSans, C.sans]]);
			const lourd = E.total ? "Overweight by " + masseHaut(E.total) + (E.sans ? ", MZFW by " + masseHaut(E.sans) : "") : E.sans ? "Over max zero fuel weight by " + masseHaut(E.sans) : "";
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
		}
	}
	PageMasse.cles = ["debit", "masse", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8"];

	/* ---------- 5. Au sol ---------- */
	class PageSol {
		constructor(r, T) {
			this.T = T;
			const b = boite(r, "carte", 0, 0, 1220, 76);
			this.bandeau = new Texte(b, "t28 gras g", 24, 0, 880, 72);
			new Bouton(b, 954, 6, 254, 60, "sol-fermer", "Close all", () => this.toutFermer());
			this.liste = ["cabine", "pilote", "coffre", "issue", "capotG", "capotD", "cales", "parc", "oxygene"].map((cle, i) => {
				const g = AU_SOL[cle], c = carte(r, (i % 3) * 412, 92 + Math.floor(i / 3) * 260, 396, 252);
				etiquette(c, "t30 gras g", 20, 12, 354, 44, g.nom);
				return {
					cle: cle, g: g, etat: new Texte(c, "t28 gras g", 20, 58, 354, 40), barre: new Barre(c, 20, 106, 352, 10),
					raison: new Texte(c, "t24 leg g", 20, 126, 354, 32), b: new Bouton(c, 16, 168, 360, 68, "sol-" + cle, "", () => T.commander(cle))
				};
			});
		}
		toutFermer() {
			const V = this.T.V;
			let n = 0, refus = "";
			["cabine", "pilote", "coffre", "issue", "capotG", "capotD", "oxygene"].forEach(cle => {
				const g = AU_SOL[cle];
				if (g.pos(V) < 0.005 && !this.T.ouvert(g)) { return; }
				const r = g.refus(V, false);
				if (r) { refus = g.nom + ": " + r.charAt(0).toLowerCase() + r.slice(1); return; }
				this.T.agir(cle, false);
				n++;
			});
			this.T.dire(refus || (n ? "Closing requested." : "Everything is already closed."), refus ? "refus" : "bon");
		}
		maj(V, n) {
			if (n % 2) { return; }
			const r = refusSol(V) || refusHelice(V);
			this.bandeau.mettre(r || "On the ground, engine off: all controls available.", r ? "ambre" : "vert");
			this.liste.forEach(q => {
				const g = q.g, x = g.pos(V), oui = this.T.ouvert(g), refus = g.refus(V, !oui);
				let mot = x > 0.995 ? g.mots[1] : x < 0.005 ? g.mots[0] : "MOVING  " + Math.round(100 * x) + "%", c = x > 0.995 ? "ambre" : x < 0.005 ? "blanc" : "cyan", aide = "";
				if (q.cle === "parc") {
					const ap = part(V.gpuApproche);
					if (V.parc > 0.5) { mot = "POWER ON"; c = "cyan"; }
					else if (x > 0.005 && x < 0.995) { mot = !oui ? "GPU LEAVING" : ap < 1 ? "GPU ARRIVING" : "CONNECTING"; }
				}
				q.etat.mettre(mot, c);
				q.barre.maj(100 * x, c === "blanc" ? "gris" : c);
				if (refus) { aide = V.sol < 0.5 ? "Not available in flight" : V.vsol > 0.5 ? "Airplane moving" : V.feu > 0.5 ? "Engine running" : demarreur(V) ? "Starter engaged" : V.np > 10 ? "Propeller still turning" : q.cle === "capotG" ? "Refit the oil cap first" : "Simulator GPU connected"; }
				q.raison.mettre(aide, "ambre");
				q.b.mettre(oui ? g.fermer : g.ouvrir, refus ? "gris" : "");
			});
		}
	}
	PageSol.cles = ["b0", "b1", "b2", "b3", "p4", "gpuDemande", "gpuApproche", "gpuCable", "capotGPos", "capotDPos", "bouchon", "oxygene", "oxygenePos"];

	/* ---------- 6. Entretien ---------- */
	class PageEntretien {
		constructor(r, T) {
			this.T = T;
			const c = carte(r, 0, 0, 760, 864, "Component wear");
			this.refus = new Texte(c, "t26 d", 330, 10, 412, 36);      /* pourquoi les boutons sont gris */
			this.lignes = PIECES.map((p, i) => {
				const y = 54 + i * 73;
				if (i) { boite(c, "filet", 20, y - 3, 718, 2); }
				etiquette(c, "t26 g", 20, y, 300, 67, p.nom);
				const k = p.u ? 1 : p.cles.length, l = (148 - (k - 1) * 8) / k;
				return {
					p: p, barres: Array.apply(null, Array(k)).map((x, j) => new Barre(c, 322 + j * (l + 8), y + 28, l, 12)), v: new Texte(c, "t26 gras d", 472, y, 136, 67),
					b: new Bouton(c, 616, y + 4, 128, 60, "entretien-" + p.n, p.bouton, () => T.demander(p.n))
				};
			});
			this.freins = new Texte(c, "t24 leg d", 160, 54 + 2 * 73, 150, 67);
			const h = carte(r, 776, 0, 444, 262, "Hours and cycles");
			this.h = ["Flight hours", "Engine hours", "Engine starts", "Landings", "Hard landings"].map((nom, i) => { etiquette(h, "t26 leg g", 20, 48 + i * 41, 250, 41, nom); return new Texte(h, "t28 gras d", 230, 48 + i * 41, 192, 41); });

			const v = carte(r, 776, 278, 444, 150, "Next due");
			this.nombre = new Texte(v, "t26 gras d", 160, 10, 262, 36);
			this.prevoir = [0, 1].map(i => ({ n: new Texte(v, "t26 g", 20, 48 + i * 46, 300, 46), v: new Texte(v, "t26 gras d", 262, 48 + i * 46, 160, 46) }));

			const u = carte(r, 776, 444, 444, 166, "Wear");
			this.actif = new Bouton(u, 226, 10, 202, 60, "entretien-actif", "", () => { const x = T.V.usure > 0.5 ? 0 : 1; T.ecrireTab("U_ACTIF", "usure", x); });
			this.vit = [1, 5, 20, 100].map((x, i) => ({ x: x, b: new Bouton(u, 16 + i * 104, 86, 100, 62, "entretien-vitesse-" + x, "\u00d7" + x, () => { T.ecrireTab("U_VITESSE", "vitesse", x); }) }));

			const z = carte(r, 776, 626, 444, 238);
			/* le refus vient avant la question : inutile de faire confirmer ce qui sera refuse */
			const gros = (y, nom, texte, n, titre, detail) => new Bouton(z, 16, y, 410, 64, "entretien-" + nom, texte, () => { const refus = T.refusTravail(); if (refus) { T.dire(refus, "refus"); return; } T.confirmer(titre, detail, () => T.demander(n)); });
			this.gros = [gros(14, "12", "Clear exceedances", 12, "Clear exceedances?", "Recorded values will be lost.\nDo this after the engine inspection."),
			gros(86, "13", "Restore airplane to new", 13, "Restore airplane to new?", "All components return to new condition.\nHours and cycles are kept."),
			gros(158, "99", "Reset everything", 99, "Reset everything?", "Components, hours, cycles and exceedances\nall restart from zero.")];
		}
		maj(V, n) {
			if (n % 5) { return; }
			const attend = this.T.travail > 0, refus = this.T.refusTravail(), L = [];
			this.refus.mettre(attend ? "" : motSol(V) || (refus ? (V.feu > 0.5 ? "Engine running" : "Starter engaged") : ""), "ambre");
			this.gros.forEach(b => b.etat.mettre(refus ? "gris" : ""));
			this.lignes.forEach(q => {
				const p = q.p, u = usureDe(p, V), vals = p.u ? [u] : p.cles.map(c => V[c]);
				q.barres.forEach((b, i) => b.maj(vals[i], couleurUsure(vals[i])));
				q.v.mettre(p.d ? p.d(V) : Math.round(u) + "%", couleurUsure(u));
				q.b.etat.mettre(attend && this.T.travail !== p.n ? "gris" : attend ? "choisi" : refus ? "gris" : u >= USURE_PREVOIR ? "appel" : "");
				L.push({ nom: p.nom.replace(/ {2}.*$/, "").replace(", 100 h", ""), u: u, d: p.d ? p.d(V) : Math.round(u) + "%" });
			});
			L.sort((a, b) => b.u - a.u);
			const nb = L.filter(x => x.u >= USURE_PREVOIR).length;
			this.nombre.mettre(nb ? nb + (nb > 1 ? " items" : " item") : "nothing urgent", nb ? couleurUsure(L[0].u) : "vert");
			this.freins.mettre(Math.round(V.freinG) + " / " + Math.round(V.freinD) + " \u00b0C");
			this.prevoir.forEach((q, i) => { q.n.mettre(L[i].nom, "blanc"); q.v.mettre(L[i].d, couleurUsure(L[i].u)); });
			this.h[0].mettre(compteur(V.hCell), "blanc"); this.h[1].mettre(compteur(V.hMot), "blanc");
			this.h[2].mettre(milliers(V.departs), "blanc"); this.h[3].mettre(milliers(V.atter), "blanc"); this.h[4].mettre(milliers(V.durs), V.durs > 0.5 ? "ambre" : "blanc");
			const actif = V.usure > 0.5, vit = V.vitesse > 0.5 ? Math.round(V.vitesse) : 1;
			this.actif.mettre(actif ? "ON" : "OFF", actif ? "choisi" : "");
			this.vit.forEach(q => q.b.etat.mettre(q.x === vit ? "choisi" : actif ? "" : "gris"));
		}
	}
	PageEntretien.cles = ["usure", "vitesse", "hCell", "hMot", "departs", "atter", "durs", "uPneuN", "uPneuG", "uPneuD", "uFreinG", "uFreinD", "uBatt", "uDemar", "uBougies", "uFiltre", "uHydrau", "uCompr", "uChaud", "uHelice", "freinG", "freinD"];

	/* ---------- 7. Vibrations et efforts ---------- */
	class PageVibrations {
		constructor(r, T) {
			this.T = T;
			const a = carte(r, 0, 0, 396, 330, "Cockpit vibration level");
			this.niveau = new Texte(a, "t96 gras c", 0, 62, 394, 108);
			this.mot = new Texte(a, "t32 gras c", 0, 176, 394, 44);
			this.barre = new Barre(a, 24, 238, 344, 16);
			etiquette(a, "t24 leg g", 24, 262, 100, 30, "0"); etiquette(a, "t24 leg d", 268, 262, 100, 30, "100");

			const b = carte(r, 412, 0, 396, 330, "Sources");
			this.parts = [["Propeller", "vibHelice"], ["Blades", "vibPales"], ["Resonance", "vibReson"], ["Stall buffet", "vibDecro"], ["Ground roll", "vibSol"]].map((q, i) => {
				const y = 54 + i * 53;
				etiquette(b, "t26 g", 20, y, 150, 48, q[0]);
				return { cle: q[1], b: new Barre(b, 172, y + 18, 138, 12), v: new Texte(b, "t28 gras d", 316, y, 58, 48) };
			});

			const c = carte(r, 824, 0, 396, 330, "Control forces");
			this.efforts = [["Elevator", "effProf", 60, "push", "pull"], ["Aileron", "effGauch", 40, "left", "right"], ["Rudder", "effDir", 150, "left", "right"]].map((q, i) => {
				const y = 50 + i * 92;
				etiquette(c, "t26 g", 20, y, 200, 36, q[0]);
				const f = boite(c, "rail", 20, y + 42, 352, 14), p = boite(f, "plein", 176, 0, 176, 14);
				boite(c, "repere", 195, y + 36, 2, 26);
				return { cle: q[1], max: q[2], mots: [q[3], q[4]], p: p, t: "", v: new Texte(c, "t28 gras d", 170, y, 202, 36) };
			});

			const g = carte(r, 0, 346, 1220, 300, "Last 60 seconds"), GX = 70, GY = 52, GL = 1126, GH = 200;
			const d = dessin(g, 0, 0, 1218, 298);
			[0, 50, 100].forEach(v => { const y = GY + GH * (1 - v / 100); trait(d, GX, y, GX + GL, y, "s-grille", 2); etiquette(g, "t24 leg d", 0, y - 16, GX - 12, 32, String(v)); });
			["-60 s", "-45 s", "-30 s", "-15 s", "now"].forEach((t, i) => etiquette(g, "t24 leg " + (i === 0 ? "g" : i === 4 ? "d" : "c"), i === 0 ? GX : i === 4 ? GX + GL - 160 : GX + GL * i / 4 - 80, GY + GH + 6, 160, 32, t));
			this.aire = new Attribut(forme(d, "path", "aire", { d: "M0 0" }), "d");
			this.courbe = new Attribut(forme(d, "path", "courbe", { d: "M0 0" }), "d");
			this.g = { x: GX, y: GY, l: GL, h: GH };
			this.version = -1;

			const m = carte(r, 0, 662, 1220, 202, "Propeller RPM");
			const col = (i, nom) => { etiquette(m, "t24 leg c", 20 + i * 296, 54, 280, 30, nom); return new Texte(m, "t36 gras c", 20 + i * 296, 84, 280, 46); };
			this.regime = col(0, "Current RPM");
			this.hz = col(1, "Main frequency");
			this.plage = col(2, "Resonance range");
			this.conseil = col(3, "Recommended RPM");
			this.phrase = new Texte(m, "t26 c", 20, 142, 1178, 44);
		}
		maj(V, n) {
			const H = this.T.vibrations, v = borner(V.vib, 0, 100);
			if (n % 2 === 0) {
				const c = v >= 60 ? "rouge" : v >= 30 ? "ambre" : "vert";
				this.niveau.mettre(String(Math.round(v)), c === "vert" ? "blanc" : c);
				this.mot.mettre(v >= 60 ? "HIGH" : v >= 30 ? "NOTICEABLE" : v >= 1 ? "NORMAL" : "NONE", c);
				this.barre.maj(v, c);
				this.parts.forEach(q => { const x = V[q.cle]; q.b.maj(x, x >= 60 ? "rouge" : x >= 30 ? "ambre" : "blanc"); q.v.mettre(String(Math.round(x)), x >= 1 ? "blanc" : "gris"); });
			}
			this.efforts.forEach(q => {
				const x = V[q.cle], f = Math.round(100 * borner(x / q.max, -1, 1)) / 100, t = f < 0 ? "translate3d(" + (176 * f).toFixed(0) + "px,0,0) scale(" + -f + ",1)" : "scale(" + f + ",1)";
				if (t !== q.t) { q.t = t; q.p.style.transform = t; }
				if (n % 2 === 0) { const w = Math.round(nMasse(Math.abs(x))); q.v.mettre(w ? q.mots[x < 0 ? 0 : 1] + "  " + w + " " + uniteMasse() : "none", w ? "blanc" : "gris"); }
			});
			if (H.version !== this.version) {
				this.version = H.version;
				const g = this.g, p = H.pts, m = p.length;
				if (m > 1) {
					let s = "";
					for (let i = 0; i < m; i++) { s += (i ? "L" : "M") + (g.x + g.l * (1 - (m - 1 - i) / 120)).toFixed(1) + " " + (g.y + g.h * (1 - p[i] / 100)).toFixed(1); }
					this.courbe.mettre(s);
					this.aire.mettre(s + "L" + (g.x + g.l) + " " + (g.y + g.h) + "L" + (g.x + g.l * (1 - (m - 1) / 120)).toFixed(1) + " " + (g.y + g.h) + "Z");
				}
			}
			if (n % 5) { return; }
			const P = H.plage(), tr = Math.round(V.regime), tourne = tr > 50, dedans = P && tourne && tr >= P.a && tr <= P.b && V.vibReson >= 5, vol = V.sol < 0.5;
			this.regime.mettre(tourne ? milliers(5 * Math.round(tr / 5)) + " RPM" : "stopped", dedans ? "ambre" : "blanc");
			this.hz.mettre(V.vibHz > 0.05 ? dec(V.vibHz, 1) + " Hz" : "-", "blanc");
			this.plage.mettre(P ? milliers(P.a) + " to " + milliers(P.b) : "none", P ? "ambre" : "blanc");
			/* en vol, le FADEC tient 1 925 tr/min : plage verte de 1 905 a 1 955 [O 2.8.7] */
			this.conseil.mettre(vol ? "1,905 to 1,955" : P ? (dedans && tr < (P.a + P.b) / 2 ? "below " + milliers(P.a) : "above " + milliers(P.b)) : "any", "vert");
			this.phrase.mettre(dedans ? "The engine mount resonates at this RPM: do not dwell here." : vol ? "In flight, the FADEC holds the propeller at 1,925 RPM." : P ? "Pass through the resonance range without pausing." : tourne ? "No resonance found since the tablet was turned on." : "Propeller stopped.", dedans ? "ambre" : "leg");
		}
	}
	PageVibrations.cles = ["vibHelice", "vibPales", "vibDecro", "vibSol", "vibHz", "effProf", "effGauch", "effDir"];

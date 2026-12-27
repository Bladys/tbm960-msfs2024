	/* ============================== 10. Pages : zone de 1220 x 864 points ============================== */

	const ETATS_FADEC = ["HORS TENSION", "AUTOTEST", "PR\u00caT, MOTEUR ARR\u00caT\u00c9", "D\u00c9MARRAGE", "MOTEUR EN MARCHE", "D\u00c9MARRAGE INTERROMPU", "ARR\u00caT DU MOTEUR", "VENTILATION MANUELLE"];
	const COULEURS_FADEC = ["gris", "cyan", "blanc", "cyan", "vert", "ambre", "blanc", "cyan"];
	const CAUSES = ["aucune", "pas d'allumage en 13 s", "Ng n'augmentait plus", "ITT au-dessus de 945 \u00b0C", "arr\u00eat demand\u00e9 par le pilote", "d\u00e9marreur au-del\u00e0 de 80 s"];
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
			legende("tParc", "Groupe de parc", 62, "g");
			legende("tCoffre", "Coffre avant", 124, "g", 127, px(-66), py(212));
			legende("tPilote", "Porte pilote", 186, "g", 120, px(-66), py(318));
			legende("tCabine", "Porte de cabine", 400, "g", 161, px(-70), py(554));
			legende("tTrain", "Train", 470, "g");
			legende("tCapots", "Capots moteur", 62, "d", 152, px(56), py(48));
			legende("tCales", "Cales de roue", 124, "d");
			legende("tFrein", "Frein de parc", 186, "d");
			legende("tIssue", "Issue de secours", 400, "d", 167, px(70), py(470));
			legende("tVolets", "Volets", 470, "d");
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
			this.tCarburant = tuile(0, "Carburant");
			this.tAutonomie = tuile(1, "Autonomie");
			this.tMasse = tuile(2, "Masse");
			this.tHuile = tuile(3, "Huile");

			const a = carte(r, 776, 0, 444, 556, "Alarmes en cours");
			this.alarmesVide = new Texte(a, "t28 gras c", 0, 236, 442, 40, "Aucune alarme");
			this.lignes = [0, 1, 2, 3, 4, 5].map(i => {
				const e = boite(a, "alarme", 14, 54 + i * 82, 414, 76), l = { e: e, etat: new Etat(e), vu: new Vu(e, false) };
				l.t = new Texte(e, "t28 gras g", 18, 4, 390, 36);
				l.s = new Texte(e, "t24 g", 18, 38, 392, 32);
				return l;
			});

			const b = carte(r, 776, 572, 444, 292, "Raccourcis");
			const bouton = (i, cle) => {
				const g = AU_SOL[cle];
				return { g: g, b: new Bouton(b, 14 + (i % 2) * 210, 54 + Math.floor(i / 2) * 76, 202, 68, "accueil-" + cle, "", () => T.commander(cle)) };
			};
			this.boutons = [bouton(0, "cabine"), bouton(1, "pilote"), bouton(2, "cales"), bouton(3, "parc")];
			new Bouton(b, 14, 54 + 2 * 76, 202, 68, "accueil-moteur", "Moteur", () => T.ouvrir(2));
			new Bouton(b, 224, 54 + 2 * 76, 202, 68, "accueil-perfs", "D\u00e9collage", () => T.ouvrir(7));
		}
		maj(V, n) {
			if (n % 2) { return; }
			const vol = V.sol < 0.5, e = etatFadec(V);
			this.situation.mettre(vol ? "EN VOL" : V.vsol > 0.5 ? "AU SOL, ROULAGE" : "AU SOL, \u00c0 L'ARR\u00caT", vol ? "cyan" : "blanc");
			this.moteur.mettre(V.feu > 0.5 ? (e === 3 ? "D\u00c9MARRAGE" : "MOTEUR EN MARCHE") : "MOTEUR ARR\u00caT\u00c9", V.feu > 0.5 ? (e === 3 ? "cyan" : "vert") : vol ? "rouge" : "blanc");
			this.helice.mettre(moteurTourne(V) ? "tourne" : "arret");
			this.ouvertures.forEach(o => {
				const x = AU_SOL[o.cle].pos(V), l = 5 + x * o.saillie;
				o.l.mettre(l.toFixed(0));
				o.x.mettre((o.cote < 0 ? o.bord - l : o.bord).toFixed(0));
				o.etat.mettre(x > 0.01 ? "ouvert" : "ferme");
			});
			const po = (t, cle) => { const g = AU_SOL[cle], x = g.pos(V); t.mettre(x > 0.995 ? g.mots[1] : x < 0.005 ? g.mots[0] : Math.round(100 * x) + " %", x > 0.005 ? "ambre" : "blanc"); };
			po(this.tCabine, "cabine"); po(this.tPilote, "pilote"); po(this.tCoffre, "coffre"); po(this.tIssue, "issue");
			const g = AU_SOL.capotG.pos(V), d = AU_SOL.capotD.pos(V);
			this.tCapots.mettre(g > 0.01 && d > 0.01 ? "OUVERTS" : g > 0.01 ? "GAUCHE OUVERT" : d > 0.01 ? "DROIT OUVERT" : "FERM\u00c9S", g > 0.01 || d > 0.01 ? "ambre" : "blanc");
			const cales = V.cales > 0.5 && !vol;
			this.tCales.mettre(cales ? "POS\u00c9ES" : "RETIR\u00c9ES", cales ? "ambre" : "blanc");
			this.tFrein.mettre(V.freinParc > 0.5 ? "SERR\u00c9" : "DESSERR\u00c9", V.freinParc > 0.5 ? "cyan" : "blanc");
			const ap = part(V.gpuApproche), ca = part(V.gpuCable), sous = V.parc > 0.5;
			this.tParc.mettre(sous ? "SOUS TENSION" : ca > 0.995 ? "BRANCH\u00c9" : ap > 0.005 ? (V.gpuDemande > 0.5 ? "ARRIVE" : "REPART") : "ABSENT", sous ? "cyan" : ap > 0.005 ? "ambre" : "blanc");
			this.chariotVu.mettre(ap > 0.005);
			this.chariotPlace.mettre("translate(" + Math.round(-36 * (1 - ap)) + " 0)");
			this.cableVu.mettre(ca > 0.5);
			this.roues.forEach(q => { const x = part(V[q.cle]); q.vu.mettre(x > 0.01); q.etat.mettre(x > 0.99 ? "sorti" : "transit"); q.cale.forEach(k => k.mettre(cales)); });
			const sorti = V.trainAv > 0.99 && V.trainG > 0.99 && V.trainD > 0.99, rentre = V.trainAv < 0.01 && V.trainG < 0.01 && V.trainD < 0.01;
			this.tTrain.mettre(sorti ? "SORTI" : rentre ? "RENTR\u00c9" : "EN MOUVEMENT", sorti ? "vert" : rentre ? "blanc" : "ambre");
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
			this.tCarburant[0].mettre(volume(total), ecartFort || Math.min(V.gauche, V.droite) < 9 ? "ambre" : "blanc");
			this.tCarburant[1].mettre("\u00e9cart " + volume(Math.abs(V.gauche - V.droite)));
			this.tAutonomie[0].mettre(heures(a), a >= 0 && a < 0.75 ? "ambre" : "blanc");
			this.tAutonomie[1].mettre(a >= 0 ? volume(V.debit) + "/h" : "moteur arr\u00eat\u00e9");
			const maxi = V.sol > 0.5 ? MASSES.roulage : MASSES.decollage;      /* meme limite que la page Masse */
			this.tMasse[0].mettre(masse(V.masse), V.masse > maxi ? "ambre" : "blanc");
			this.tMasse[1].mettre("maxi " + masse(maxi));
			this.tHuile[0].mettre(V.uHuile <= 1.05 ? "BON" : "- " + huile(V.uHuile), V.uHuile > 3 ? "rouge" : V.uHuile > 1.05 ? "ambre" : "vert");
			this.tHuile[1].mettre(V.uHuile <= 1.05 ? "niveau normal" : "\u00e0 compl\u00e9ter");

			const L = this.T.alarmes, trop = L.length > 6;
			this.lignes.forEach((l, k) => {
				const x = L[k];
				l.vu.mettre(!!x);
				if (!x) { return; }
				if (trop && k === 5) { l.etat.mettre("1"); l.t.mettre("ET " + (L.length - 5) + " AUTRES"); const al = L.slice(5).filter(a => a.n >= 2).length, me = L.length - 5 - al; l.s.mettre((al ? al + (al > 1 ? " alarmes" : " alarme") : "") + (al && me ? " et " : "") + (me ? me + (me > 1 ? " messages" : " message") : "")); return; }
				l.etat.mettre(String(x.n)); l.t.mettre(x.t); l.s.mettre(x.s);
			});
			this.alarmesVide.mettre(L.length ? "" : "Aucune alarme", "vert");
			const court = { "Porte de cabine": "cabine", "Porte pilote": "pilote" };
			this.boutons.forEach(q => { const oui = this.T.ouvert(q.g), refus = q.g.refus(V, !oui); q.b.mettre((oui ? q.g.fermer : q.g.ouvrir) + " " + (court[q.g.nom] || (q.g === AU_SOL.cales ? "cales" : "GPU")), refus ? "gris" : ""); });
		}
	}
	PageAccueil.cles = ["b0", "b1", "b2", "b3", "debit", "masse", "p4", "freinParc", "gpuDemande", "gpuApproche", "gpuCable", "capotGPos", "capotDPos", "bouchon", "volets", "voletsAngle", "trainAv", "trainG", "trainD"];

	/* ---------- 2. Moteur et FADEC ---------- */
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
				couple: jauge(0, 0, 293, 190, "Couple", "%", JAUGES.couple, true), itt: jauge(309, 0, 293, 190, "ITT", "\u00b0C", JAUGES.itt, true),
				ng: jauge(618, 0, 293, 190, "Ng", "%", JAUGES.ng, true), regime: jauge(927, 0, 293, 190, "H\u00e9lice", "tr/min", JAUGES.helice, true),
				huileP: jauge(0, 206, 293, 154, "Huile", "psi", JAUGES.huileP), huileT: jauge(309, 206, 293, 154, "Huile", "\u00b0C", JAUGES.huileT), debit: jauge(618, 206, 293, 154, "D\u00e9bit", "", JAUGES.debit)
			};
			this.debitUnite = new Texte(this.j.debit.v.e.parentNode, "t26 leg d", 20, 10, 251, 36);
			const p = carte(r, 927, 206, 293, 154, "Protections");
			this.prot = [["protTrq", "Couple"], ["protNg", "Ng"], ["protNp", "R\u00e9gime"], ["protPas", "Pas"]].map((q, i) => ({ cle: q[0], e: new Etat(etiquette(p, "puce t24 gras c", 16 + (i % 2) * 132, 50 + Math.floor(i / 2) * 48, 126, 42, q[1])) }));

			const f = carte(r, 0, 376, 748, 488, "FADEC");
			this.etat = new Texte(f, "t40 gras g", 20, 48, 700, 52);
			this.voie = new Texte(f, "t26 gras d", 380, 10, 346, 36);
			/* chronologie : quatre etapes et le trait qui avance */
			this.rail = boite(f, "rail", 96, 148, 552, 6);
			this.fil = boite(this.rail, "plein rougeRay", 0, 0, 552, 6);
			this.filT = "";
			this.etapes = ["D\u00e9marreur", "Allumage", "Sortie du drapeau", "Ralenti"].map((nom, i) => {
				const x = 96 + i * 184, e = boite(f, "etape", x - 15, 136, 30, 30);
				etiquette(f, "t24 c leg", x - 98, 176, 196, 32, nom);
				const t = new Texte(f, "t32 gras c", x - 80, 208, 160, 42);
				etiquette(f, "t24 c leg", x - 98, 250, 196, 30, i ? "rep\u00e8re " + REPERES_DEMARRAGE[i] + " s" : "d\u00e9part");
				return { e: new Etat(e), t: t };
			});
			boite(f, "filet", 20, 296, 706, 2);
			const ligne = (i, nom) => { etiquette(f, "t26 leg g", 20, 306 + i * 44, 360, 44, nom); return new Texte(f, "t28 gras d", 330, 306 + i * 44, 396, 44); };
			this.sequences = ligne(0, "Essais de suite");
			this.attente = ligne(1, "Prochain d\u00e9marrage");
			this.cause = ligne(2, "Derni\u00e8re interruption");
			this.ventil = ligne(3, "Ventilation du moteur");

			const d = carte(r, 764, 376, 456, 488, "D\u00e9passements");
			this.nb = new Texte(d, "t26 gras d", 240, 10, 194, 36);
			etiquette(d, "t24 leg d", 150, 50, 170, 30, "maximum");
			etiquette(d, "t24 leg d", 324, 50, 110, 30, "dur\u00e9e");
			this.dep = [["Couple", "depTrq", v => dec(v, 0) + " %"], ["Ng", "depNg", v => dec(v, 1) + " %"], ["ITT", "depItt", v => milliers(v) + " \u00b0C"], ["H\u00e9lice", "depNp", v => milliers(v) + " tr"], ["Vitesse", "depVmo", v => dec(v, 0) + " kt"]].map((q, i) => {
				const y = 86 + i * 62;
				boite(d, "filet", 20, y, 414, 2);
				etiquette(d, "t28 g", 20, y + 6, 140, 52, q[0]);
				return { cle: q[1], f: q[2], m: new Texte(d, "t28 gras d", 130, y + 6, 190, 52), s: new Texte(d, "t28 gras d", 324, y + 6, 110, 52) };
			});
			new Bouton(d, 16, 408, 420, 64, "moteur-entretien", "Voir l'entretien", () => T.ouvrir(5));
		}
		maj(V, n) {
			const q = couleursMoteur(V), j = this.j, S = this.T;
			j.couple.v.mettre(dec(V.couple, 0), q.couple); j.couple.r.maj(V.couple);
			j.itt.v.mettre(milliers(V.itt), q.itt); j.itt.r.maj(V.itt);
			j.ng.v.mettre(dec(V.ng, 1), q.ng); j.ng.r.maj(V.ng);
			j.regime.v.mettre(milliers(5 * Math.round(V.regime / 5)), q.regime); j.regime.r.maj(V.regime);
			const D = S.demarrage, e = etatFadec(V), tourne = D.actif;
			if (tourne || n % 5 === 0) {
				const faits = D.t.filter(x => x !== null).length;
				this.etapes.forEach((k, i) => {
					const t = D.t[i];
					k.e.mettre(t !== null ? "fait" : tourne && i === faits ? "encours" : "attend");
					k.t.mettre(t === null ? (tourne && i === faits ? dec(V.demT, 0) + " s" : "-") : dec(t, 1) + " s", t !== null ? "blanc" : tourne && i === faits ? "cyan" : "gris");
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
			this.debitUnite.mettre(uniteVolume() + "/h");
			this.prot.forEach(k => k.e.mettre(V[k.cle] > 0.5 ? "actif" : "repos"));
			this.etat.mettre(ETATS_FADEC[e], COULEURS_FADEC[e]);
			this.voie.mettre(e === 0 ? "" : V.voie > 1.5 ? "Voie B aux commandes" : "Voie A aux commandes", "blanc");
			this.sequences.mettre(Math.round(V.demNb) + "", V.demNb >= 3 ? "ambre" : "blanc");
			const enMarche = V.feu > 0.5;
			this.attente.mettre(enMarche ? "moteur en marche" : V.attente > 0.5 ? "attendre " + chrono(V.attente) : e === 0 ? "hors tension" : "possible", enMarche || e === 0 ? "blanc" : V.attente > 0.5 ? "ambre" : "vert");
			const c = borner(Math.round(V.cause), 0, 5);
			this.cause.mettre(CAUSES[c], c ? "ambre" : "blanc");
			this.ventil.mettre(V.ventil > 0.5 ? "encore " + Math.ceil(V.ventil) + " s" : "arr\u00eat\u00e9e", V.ventil > 0.5 ? "cyan" : "blanc");
			const nb = Math.round(V.depNb);
			this.nb.mettre(nb ? nb + (nb > 1 ? " enregistr\u00e9s" : " enregistr\u00e9") : "aucun", nb ? "ambre" : "vert");
			this.dep.forEach(k => { const m = V[k.cle + "Max"], s = V[k.cle + "S"], oui = m > 0; k.m.mettre(oui ? k.f(m) : "-", oui ? "ambre" : "gris"); k.s.mettre(oui ? (s < 100 ? dec(s, 0) + " s" : chrono(s)) : "-", oui ? "ambre" : "gris"); });
		}
	}
	PageMoteur.cles = ["couple", "huileP", "huileT", "debit", "voie", "cause", "demNb", "ventil", "protNg", "protTrq", "protNp", "protPas", "trq103", "itt850", "itt900", "ng104", "np2030", "depNb", "depTrqMax", "depTrqS", "depNgMax", "depNgS", "depIttMax", "depIttS", "depNpMax", "depNpS", "depVmoMax", "depVmoS"];

	/* ---------- 3. Carburant et masse ---------- */
	class PageMasse {
		constructor(r, T) {
			this.T = T;
			this.choix = 0;
			/* carburant */
			const c = carte(r, 0, 0, 560, 250, "Carburant");
			this.cuves = [["Gauche", 20], ["Droite", 384]].map(q => {
				etiquette(c, "t24 leg c", q[1], 46, 154, 30, q[0]);
				const e = boite(c, "cuve", q[1], 78, 154, 100), p = boite(e, "plein", 0, 0, 150, 96);
				return { p: p, etat: new Etat(p), t: "", v: new Texte(e, "t36 gras c ombre", 0, 26, 150, 44) };
			});
			this.total = new Texte(c, "t48 gras c", 176, 74, 206, 56);
			this.ecart = new Texte(c, "t26 c", 176, 132, 206, 34);
			this.bas = [0, 1].map(i => { etiquette(c, "t26 leg g", 20 + i * 280, 194, 140, 40, ["Autonomie", "D\u00e9bit"][i]); return new Texte(c, "t28 gras d", 110 + i * 280, 194, 148, 40); });

			/* chargement : sieges et soutes */
			const s = carte(r, 0, 266, 560, 598, "Chargement");
			this.ordre = [7, 0, 1, 2, 3, 4, 5, 6];
			this.places = {};
			this.ordre.forEach(i => {
				const p = POSTES[i], rangee = i === 7 ? 0 : i === 6 ? 4 : 1 + Math.floor(i / 2), large = i >= 6;
				const e = boite(s, "place", large ? 20 : i % 2 ? 284 : 20, 52 + rangee * 72, large ? 516 : 252, 64);
				e.setAttribute("nom", "masse-poste-" + p.n);
				etiquette(e, "t24 leg g", 14, 0, 190, 60, p.nom);
				this.places[i] = { e: new Etat(e), v: new Texte(e, "t28 gras d", large ? 330 : 100, 0, large ? 166 : 136, 60) };
				toucher(e, () => { this.choix = i; this.peindre(); });
			});
			const b = (x, y, l, nom, texte, f) => new Bouton(s, x, y, l, 68, "masse-" + nom, texte, f);
			b(20, 426, 120, "moins", "-", () => this.ajouter(-1));
			this.valeur = new Texte(s, "t40 gras c", 146, 426, 268, 68);
			b(420, 426, 120, "plus", "+", () => this.ajouter(1));
			b(20, 508, 168, "vide", "Vide", () => this.fixer(0));
			this.adulte = b(196, 508, 168, "adulte", "", () => this.fixer(this.type()));
			b(372, 508, 168, "maxi", "Maxi", () => this.fixer(POSTES[this.choix].max));

			/* enveloppe du manuel */
			const g = carte(r, 576, 0, 644, 560, "Centrage, en % de la corde"), GX = 92, GY = 56, GL = 528, GH = 440;
			const M0 = 4400, M1 = 7800, C0 = 12, C1 = 38, px = v => GX + GL * (v - C0) / (C1 - C0), py = m => GY + GH * (M1 - m) / (M1 - M0);
			this.px = px; this.py = py;
			const d = dessin(g, 0, 0, 642, 558);
			for (let v = 14; v <= 36; v += 4) { trait(d, px(v), GY, px(v), GY + GH, "s-grille", 2); etiquette(g, "t24 leg c", px(v) - 40, GY + GH + 6, 80, 30, String(v)); }
			(kg() ? [2000, 2500, 3000, 3500] : [4500, 5500, 6500, 7500]).forEach(v => { const m = kg() ? v / KILO : v; if (m > M1) { return; } trait(d, GX, py(m), GX + GL, py(m), "s-grille", 2); etiquette(g, "t24 leg d", 0, py(m) - 16, GX - 10, 32, milliers(v)); });
			const pts = l => l.map(q => px(q[1]).toFixed(1) + " " + py(q[0]).toFixed(1));
			const poly = pts([[M0, 14]].concat(CENTRAGE_AVANT)).concat(pts(CENTRAGE_ARRIERE.slice().reverse().concat([[M0, 35.5]])));
			forme(d, "path", "enveloppe", { d: "M" + poly.join("L") + "Z" });
			/* les trois masses limites */
			[[MASSES.decollage, "MTOW"], [MASSES.atterrissage, "MLW"], [MASSES.sansCarburant, "MZFW"]].forEach(q => {
				trait(d, GX, py(q[0]), GX + GL, py(q[0]), "s-limite", 2);
				etiquette(g, "t24 leg g", GX + 8, py(q[0]) + 2, 90, 30, q[1]);
			});
			this.trajet = new Attribut(forme(d, "path", "trajet", { d: "M0 0" }), "d");
			this.pSans = new Attribut(forme(d, "circle", "point-vide", { cx: 0, cy: 0, r: 9 }), "transform");
			const pt = forme(d, "circle", "point", { cx: 0, cy: 0, r: 12 });
			this.pTotal = new Attribut(pt, "transform");
			this.pEtat = new Etat(pt);

			const t = carte(r, 576, 576, 644, 288);
			this.verdict = new Texte(t, "t32 gras c verdict", 16, 14, 610, 52);
			const lig = (i, nom) => { const x = 20 + (i % 2) * 314, y = 76 + Math.floor(i / 2) * 50; etiquette(t, "t26 leg g", x, y, 180, 50, nom); return new Texte(t, "t28 gras d", x + 120, y, 168, 50); };
			this.lignes = [lig(0, "Avion vide"), lig(1, "Masse totale"), lig(2, "Charge"), lig(3, "Centrage"), lig(6, "Carburant"), lig(7, "Marge"), lig(4, "Sans carburant"), lig(5, "R\u00e9servoirs vides")];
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
			if (lb > p.max + 0.01) { this.T.dire(p.nom + " : " + masse(p.max) + " au plus.", "refus"); }
		}
		/* pas de 10 lb ou de 5 kg, sur des valeurs rondes */
		ajouter(sens) {
			const p = POSTES[this.choix], u = kg() ? KILO : 1, a = kg() ? 5 : 10, x = this.T.V["s" + p.n] * u;
			this.fixer((sens > 0 ? (Math.floor(x / a + 0.001) + 1) * a : (Math.ceil(x / a - 0.001) - 1) * a) / u);
		}
		peindre() {
			const V = this.T.V;
			this.ordre.forEach(i => { const w = V["s" + (i + 1)], q = this.places[i]; q.e.mettre(i === this.choix ? "choisi" : w > 0.5 ? "charge" : "vide"); q.v.mettre(w > 0.5 ? masse(w) : "vide", w > 0.5 ? "blanc" : "gris"); });
			this.valeur.mettre(masse(V["s" + (this.choix + 1)]), "blanc");
			this.adulte.mettre(this.choix < 6 ? "1 adulte" : masse(this.type()), "");
		}
		maj(V, n) {
			if (n % 2) { return; }
			const C = chargement(V), sol = V.sol > 0.5, L = limites(C, sol), ecartG = Math.abs(V.gauche - V.droite), a = autonomie(V);
			[V.gauche, V.droite].forEach((q, i) => {
				const c = this.cuves[i], h = Math.round(96 * borner(q / RESERVOIR, 0, 1)), t = "translate3d(0," + (96 - h) + "px,0)";
				if (t !== c.t) { c.t = t; c.p.style.transform = t; }
				c.etat.mettre(q < 9 ? "ambre" : "bleu");
				c.v.mettre(volume(q), "blanc");
			});
			this.total.mettre(volume(V.gauche + V.droite), "blanc");
			this.ecart.mettre("\u00e9cart " + volume(ecartG), ecartG > ECART_MAX ? "ambre" : "leg");
			this.bas[0].mettre(heures(a), a >= 0 && a < 0.75 ? "ambre" : "blanc");
			this.bas[1].mettre(volume(V.debit) + "/h", "blanc");
			this.peindre();
			const tr = (g, m) => "translate(" + this.px(borner(g, 12, 38)).toFixed(1) + " " + this.py(borner(m, 4400, 7800)).toFixed(1) + ")";
			this.pTotal.mettre(tr(C.cg, C.total));
			this.pSans.mettre(tr(C.cgSans, C.sans));
			this.trajet.mettre("M" + this.px(borner(C.cg, 12, 38)).toFixed(1) + " " + this.py(borner(C.total, 4400, 7800)).toFixed(1) + "L" + this.px(borner(C.cgSans, 12, 38)).toFixed(1) + " " + this.py(borner(C.sans, 4400, 7800)).toFixed(1));
			this.pEtat.mettre(L.length ? "hors" : "bon");
			this.verdict.mettre(L.length ? L[0] : "Dans les limites du manuel", L.length ? "rouge" : "vert");
			const q = this.lignes, marge = (sol ? MASSES.roulage : MASSES.decollage) - C.total;      /* meme limite que le verdict */
			q[0].mettre(masse(VIDE.masse), "blanc"); q[1].mettre(masse(C.total), C.total > (sol ? MASSES.roulage : MASSES.decollage) ? "ambre" : "blanc");
			q[2].mettre(masse(C.charge), "blanc"); q[3].mettre(dec(C.cg, 1) + " %", "blanc");
			q[4].mettre(masse(C.carburant), "blanc"); q[5].mettre(masse(marge), marge < 0 ? "ambre" : "blanc");
			q[6].mettre(masse(C.sans), C.sans > MASSES.sansCarburant ? "ambre" : "blanc"); q[7].mettre(dec(C.cgSans, 1) + " %", "blanc");
		}
	}
	PageMasse.cles = ["debit", "masse", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8"];

	/* ---------- 4. Au sol ---------- */
	class PageSol {
		constructor(r, T) {
			this.T = T;
			const b = boite(r, "carte", 0, 0, 1220, 76);
			this.bandeau = new Texte(b, "t28 gras g", 24, 0, 880, 72);
			new Bouton(b, 954, 6, 254, 60, "sol-fermer", "Tout fermer", () => this.toutFermer());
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
				if (r) { refus = g.nom + " : " + r.charAt(0).toLowerCase() + r.slice(1); return; }
				this.T.agir(cle, false);
				n++;
			});
			this.T.dire(refus || (n ? "Fermeture demand\u00e9e." : "Tout est d\u00e9j\u00e0 ferm\u00e9."), refus ? "refus" : "bon");
		}
		maj(V, n) {
			if (n % 2) { return; }
			const r = refusSol(V) || refusHelice(V);
			this.bandeau.mettre(r || "Avion au sol, moteur arr\u00eat\u00e9 : tout est permis.", r ? "ambre" : "vert");
			this.liste.forEach(q => {
				const g = q.g, x = g.pos(V), oui = this.T.ouvert(g), refus = g.refus(V, !oui);
				let mot = x > 0.995 ? g.mots[1] : x < 0.005 ? g.mots[0] : "EN MOUVEMENT  " + Math.round(100 * x) + " %", c = x > 0.995 ? "ambre" : x < 0.005 ? "blanc" : "cyan", aide = "";
				if (q.cle === "parc") {
					const ap = part(V.gpuApproche);
					if (V.parc > 0.5) { mot = "SOUS TENSION"; c = "cyan"; }
					else if (x > 0.005 && x < 0.995) { mot = !oui ? "D\u00c9PART DU CHARIOT" : ap < 1 ? "LE CHARIOT ARRIVE" : "BRANCHEMENT"; }
				}
				q.etat.mettre(mot, c);
				q.barre.maj(100 * x, c === "blanc" ? "gris" : c);
				if (refus) { aide = V.sol < 0.5 ? "Impossible en vol" : V.vsol > 0.5 ? "Avion en mouvement" : V.feu > 0.5 ? "Moteur en marche" : demarreur(V) ? "Le d\u00e9marreur tourne" : V.np > 10 ? "L'h\u00e9lice tourne encore" : q.cle === "capotG" ? "Bouchon d'huile \u00e0 remettre" : "Groupe du simulateur branch\u00e9"; }
				q.raison.mettre(aide, "ambre");
				q.b.mettre(oui ? g.fermer : g.ouvrir, refus ? "gris" : "");
			});
		}
	}
	PageSol.cles = ["b0", "b1", "b2", "b3", "p4", "gpuDemande", "gpuApproche", "gpuCable", "capotGPos", "capotDPos", "bouchon", "oxygene", "oxygenePos"];

	/* ---------- 5. Entretien ---------- */
	class PageEntretien {
		constructor(r, T) {
			this.T = T;
			const c = carte(r, 0, 0, 760, 864, "Usure des pi\u00e8ces");
			this.lignes = PIECES.map((p, i) => {
				const y = 54 + i * 73;
				if (i) { boite(c, "filet", 20, y - 3, 718, 2); }
				etiquette(c, "t26 g", 20, y, 300, 67, p.nom);
				const k = p.u ? 1 : p.cles.length, l = (148 - (k - 1) * 8) / k;
				return {
					p: p, barres: Array.apply(null, Array(k)).map((x, j) => new Barre(c, 322 + j * (l + 8), y + 28, l, 12)), v: new Texte(c, "t26 gras d", 472, y, 136, 67),
					b: new Bouton(c, 616, y + 4, 128, 58, "entretien-" + p.n, p.bouton, () => T.demander(p.n))
				};
			});
			this.freins = new Texte(c, "t24 leg d", 160, 54 + 2 * 73, 150, 67);
			const h = carte(r, 776, 0, 444, 262, "Heures et cycles");
			this.h = ["Heures de vol", "Heures moteur", "D\u00e9marrages", "Atterrissages", "dont durs"].map((nom, i) => { etiquette(h, "t26 leg g", 20, 48 + i * 41, 250, 41, nom); return new Texte(h, "t28 gras d", 230, 48 + i * 41, 192, 41); });

			const v = carte(r, 776, 278, 444, 150, "\u00c0 pr\u00e9voir");
			this.nombre = new Texte(v, "t26 gras d", 160, 10, 262, 36);
			this.prevoir = [0, 1].map(i => ({ n: new Texte(v, "t26 g", 20, 48 + i * 46, 300, 46), v: new Texte(v, "t26 gras d", 262, 48 + i * 46, 160, 46) }));

			const u = carte(r, 776, 444, 444, 166, "Usure");
			this.actif = new Bouton(u, 226, 10, 202, 60, "entretien-actif", "", () => { const x = T.V.usure > 0.5 ? 0 : 1; T.ecrireTab("U_ACTIF", "usure", x); });
			this.vit = [1, 5, 20, 100].map((x, i) => ({ x: x, b: new Bouton(u, 16 + i * 104, 86, 100, 62, "entretien-vitesse-" + x, "\u00d7 " + x, () => { T.ecrireTab("U_VITESSE", "vitesse", x); }) }));

			const z = carte(r, 776, 626, 444, 238);
			const gros = (y, nom, texte, n, titre, detail) => new Bouton(z, 16, y, 410, 64, "entretien-" + nom, texte, () => T.confirmer(titre, detail, () => T.demander(n)));
			gros(14, "12", "Effacer les d\u00e9passements", 12, "Effacer les d\u00e9passements ?", "Les valeurs enregistr\u00e9es seront perdues.\n\u00c0 faire apr\u00e8s la visite du moteur.");
			gros(86, "13", "Remettre l'avion \u00e0 neuf", 13, "Remettre l'avion \u00e0 neuf ?", "Toutes les pi\u00e8ces reviennent \u00e0 neuf.\nLes heures et les cycles sont gard\u00e9s.");
			gros(158, "99", "Tout remettre \u00e0 z\u00e9ro", 99, "Tout remettre \u00e0 z\u00e9ro ?", "Pi\u00e8ces, heures, cycles et d\u00e9passements repartent de z\u00e9ro.");
		}
		maj(V, n) {
			if (n % 5) { return; }
			const attend = this.T.travail > 0, L = [];
			this.lignes.forEach(q => {
				const p = q.p, u = usureDe(p, V), vals = p.u ? [u] : p.cles.map(c => V[c]);
				q.barres.forEach((b, i) => b.maj(vals[i], couleurUsure(vals[i])));
				q.v.mettre(p.d ? p.d(V) : Math.round(u) + " %", couleurUsure(u));
				q.b.etat.mettre(attend && this.T.travail !== p.n ? "gris" : attend ? "choisi" : u >= USURE_PREVOIR ? "appel" : "");
				L.push({ nom: p.nom.replace(/ {2}.*$/, "").replace(", 100 h", ""), u: u, d: p.d ? p.d(V) : Math.round(u) + " %" });
			});
			L.sort((a, b) => b.u - a.u);
			const nb = L.filter(x => x.u >= USURE_PREVOIR).length;
			this.nombre.mettre(nb ? nb + (nb > 1 ? " travaux" : " travail") : "rien d'urgent", nb ? couleurUsure(L[0].u) : "vert");
			this.freins.mettre(Math.round(V.freinG) + " / " + Math.round(V.freinD) + " \u00b0C");
			this.prevoir.forEach((q, i) => { q.n.mettre(L[i].nom, "blanc"); q.v.mettre(L[i].d, couleurUsure(L[i].u)); });
			this.h[0].mettre(compteur(V.hCell), "blanc"); this.h[1].mettre(compteur(V.hMot), "blanc");
			this.h[2].mettre(milliers(V.departs), "blanc"); this.h[3].mettre(milliers(V.atter), "blanc"); this.h[4].mettre(milliers(V.durs), V.durs > 0.5 ? "ambre" : "blanc");
			const actif = V.usure > 0.5, vit = V.vitesse > 0.5 ? Math.round(V.vitesse) : 1;
			this.actif.mettre(actif ? "ACTIVE" : "ARR\u00caT\u00c9E", actif ? "choisi" : "");
			this.vit.forEach(q => q.b.etat.mettre(q.x === vit ? "choisi" : actif ? "" : "gris"));
		}
	}
	PageEntretien.cles = ["usure", "vitesse", "hCell", "hMot", "departs", "atter", "durs", "uPneuN", "uPneuG", "uPneuD", "uFreinG", "uFreinD", "uBatt", "uDemar", "uBougies", "uFiltre", "uHydrau", "uCompr", "uChaud", "uHelice", "freinG", "freinD"];

	/* ---------- 6. Vibrations et efforts ---------- */
	class PageVibrations {
		constructor(r, T) {
			this.T = T;
			const a = carte(r, 0, 0, 396, 330, "Niveau dans le poste");
			this.niveau = new Texte(a, "t96 gras c", 0, 62, 394, 108);
			this.mot = new Texte(a, "t32 gras c", 0, 176, 394, 44);
			this.barre = new Barre(a, 24, 238, 344, 16);
			etiquette(a, "t24 leg g", 24, 262, 100, 30, "0"); etiquette(a, "t24 leg d", 268, 262, 100, 30, "100");

			const b = carte(r, 412, 0, 396, 330, "D'o\u00f9 viennent-elles ?");
			this.parts = [["H\u00e9lice", "vibHelice"], ["Pales", "vibPales"], ["R\u00e9sonance", "vibReson"], ["D\u00e9crochage", "vibDecro"], ["Roulage", "vibSol"]].map((q, i) => {
				const y = 54 + i * 53;
				etiquette(b, "t26 g", 20, y, 150, 48, q[0]);
				return { cle: q[1], b: new Barre(b, 172, y + 18, 138, 12), v: new Texte(b, "t28 gras d", 316, y, 58, 48) };
			});

			const c = carte(r, 824, 0, 396, 330, "Efforts aux commandes");
			this.efforts = [["Profondeur", "effProf", 60, "pousser", "tirer"], ["Gauchissement", "effGauch", 40, "gauche", "droite"], ["Direction", "effDir", 150, "gauche", "droite"]].map((q, i) => {
				const y = 50 + i * 92;
				etiquette(c, "t26 g", 20, y, 200, 36, q[0]);
				const f = boite(c, "rail", 20, y + 42, 352, 14), p = boite(f, "plein", 176, 0, 176, 14);
				boite(c, "repere", 195, y + 36, 2, 26);
				return { cle: q[1], max: q[2], mots: [q[3], q[4]], p: p, t: "", v: new Texte(c, "t28 gras d", 170, y, 202, 36) };
			});

			const g = carte(r, 0, 346, 1220, 300, "60 derni\u00e8res secondes"), GX = 70, GY = 52, GL = 1126, GH = 200;
			const d = dessin(g, 0, 0, 1218, 298);
			[0, 50, 100].forEach(v => { const y = GY + GH * (1 - v / 100); trait(d, GX, y, GX + GL, y, "s-grille", 2); etiquette(g, "t24 leg d", 0, y - 16, GX - 12, 32, String(v)); });
			["- 60 s", "- 45 s", "- 30 s", "- 15 s", "maintenant"].forEach((t, i) => etiquette(g, "t24 leg " + (i === 0 ? "g" : i === 4 ? "d" : "c"), i === 0 ? GX : i === 4 ? GX + GL - 160 : GX + GL * i / 4 - 80, GY + GH + 6, 160, 32, t));
			this.aire = new Attribut(forme(d, "path", "aire", { d: "M0 0" }), "d");
			this.courbe = new Attribut(forme(d, "path", "courbe", { d: "M0 0" }), "d");
			this.g = { x: GX, y: GY, l: GL, h: GH };
			this.version = -1;

			const m = carte(r, 0, 662, 1220, 202, "R\u00e9gime de l'h\u00e9lice");
			const col = (i, nom) => { etiquette(m, "t24 leg c", 20 + i * 296, 54, 280, 30, nom); return new Texte(m, "t36 gras c", 20 + i * 296, 84, 280, 46); };
			this.regime = col(0, "R\u00e9gime actuel");
			this.hz = col(1, "Fr\u00e9quence principale");
			this.plage = col(2, "R\u00e9sonance rencontr\u00e9e");
			this.conseil = col(3, "R\u00e9gime conseill\u00e9");
			this.phrase = new Texte(m, "t26 c", 20, 142, 1178, 44);
		}
		maj(V, n) {
			const H = this.T.vibrations, v = borner(V.vib, 0, 100);
			if (n % 2 === 0) {
				const c = v >= 60 ? "rouge" : v >= 30 ? "ambre" : "vert";
				this.niveau.mettre(String(Math.round(v)), c === "vert" ? "blanc" : c);
				this.mot.mettre(v >= 60 ? "FORTES" : v >= 30 ? "SENSIBLES" : v >= 1 ? "NORMALES" : "AUCUNE", c);
				this.barre.maj(v, c);
				this.parts.forEach(q => { const x = V[q.cle]; q.b.maj(x, x >= 60 ? "rouge" : x >= 30 ? "ambre" : "blanc"); q.v.mettre(String(Math.round(x)), x >= 1 ? "blanc" : "gris"); });
			}
			this.efforts.forEach(q => {
				const x = V[q.cle], f = Math.round(100 * borner(x / q.max, -1, 1)) / 100, t = f < 0 ? "translate3d(" + (176 * f).toFixed(0) + "px,0,0) scale(" + -f + ",1)" : "scale(" + f + ",1)";
				if (t !== q.t) { q.t = t; q.p.style.transform = t; }
				if (n % 2 === 0) { const w = Math.round(nMasse(Math.abs(x))); q.v.mettre(w ? q.mots[x < 0 ? 0 : 1] + "  " + w + " " + uniteMasse() : "aucun", w ? "blanc" : "gris"); }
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
			this.regime.mettre(tourne ? milliers(5 * Math.round(tr / 5)) + " tr/min" : "arr\u00eat\u00e9e", dedans ? "ambre" : "blanc");
			this.hz.mettre(V.vibHz > 0.05 ? dec(V.vibHz, 1) + " Hz" : "- -", "blanc");
			this.plage.mettre(P ? milliers(P.a) + " \u00e0 " + milliers(P.b) : "aucune", P ? "ambre" : "blanc");
			/* en vol, le FADEC tient 1 925 tr/min : plage verte de 1 905 a 1 955 [O 2.8.7] */
			this.conseil.mettre(vol ? "1 905 \u00e0 1 955" : P ? (dedans && tr < (P.a + P.b) / 2 ? "moins de " + milliers(P.a) : "plus de " + milliers(P.b)) : "libre", "vert");
			this.phrase.mettre(dedans ? "Le montage du moteur r\u00e9sonne \u00e0 ce r\u00e9gime : ne vous y attardez pas." : vol ? "En vol, le FADEC garde l'h\u00e9lice \u00e0 1 925 tr/min." : P ? "Traversez la plage de r\u00e9sonance sans vous y arr\u00eater." : tourne ? "Aucune r\u00e9sonance rencontr\u00e9e depuis l'allumage de la tablette." : "H\u00e9lice arr\u00eat\u00e9e.", dedans ? "ambre" : "leg");
		}
	}
	PageVibrations.cles = ["vibHelice", "vibPales", "vibDecro", "vibSol", "vibHz", "effProf", "effGauch", "effDir"];

	/* ---------- 7. Performances ---------- */
	class PagePerfs {
		constructor(r, T) {
			this.T = T;
			this.choix = { masse: null, alt: null, temp: null, separateur: null };   /* null : valeur du moment */
			this.vent = 0;
			this.piste = 0;
			this.cle = "";
			const c = carte(r, 0, 0, 1220, 282, "Conditions");
			new Bouton(c, 862, 8, 342, 56, "perfs-moment", "Valeurs du moment", () => { this.choix = { masse: null, alt: null, temp: null, separateur: null }; this.mesurerVent(); });
			const reglage = (i, nom, cle, plus) => {
				const x = 16 + i * 298;
				etiquette(c, "t26 leg c", x, 70, 290, 34, nom);
				const v = new Texte(c, "t40 gras c", x, 104, 290, 50), s = new Texte(c, "t24 c", x, 152, 290, 32);
				if (plus) { new Bouton(c, x + 6, 194, 134, 70, "perfs-" + cle + "-moins", "-", () => plus(-1)); new Bouton(c, x + 148, 194, 134, 70, "perfs-" + cle + "-plus", "+", () => plus(1)); }
				return { v: v, s: s };
			};
			this.rMasse = reglage(0, "Masse", "masse", s => { const u = kg() ? KILO : 1, a = kg() ? 50 : 100, x = this.valeurs().masse * u; this.choix.masse = borner((s > 0 ? Math.floor(x / a + 0.001) + 1 : Math.ceil(x / a - 0.001) - 1) * a / u, 4800, 7650); });
			this.rAlt = reglage(1, "Altitude-pression", "altitude", s => { const x = this.valeurs().alt; this.choix.alt = borner((s > 0 ? Math.floor(x / 500 + 0.001) + 1 : Math.ceil(x / 500 - 0.001) - 1) * 500, -1000, 10000); });
			this.rTemp = reglage(2, "Temp\u00e9rature", "temperature", s => { this.choix.temp = borner(Math.round(this.valeurs().temp) + s, -50, 55); });
			this.rVent = reglage(3, "Vent dans l'axe", "vent", s => { this.vent = borner((s > 0 ? Math.floor(this.vent / 5 + 0.001) + 1 : Math.ceil(this.vent / 5 - 0.001) - 1) * 5, -10, 30); });

			this.bPiste = new Bouton(r, 0, 298, 602, 68, "perfs-piste", "", () => { this.piste = (this.piste + 1) % PISTES.length; });
			this.bSep = new Bouton(r, 618, 298, 602, 68, "perfs-separateur", "", () => { this.choix.separateur = !this.valeurs().separateur; });

			const bloc = (i, titre, lignes) => {
				const b = carte(r, i * 412, 382, 396, 406);
				etiquette(b, "t30 gras g", 20, 12, 354, 40, titre);
				/* deux calques : les valeurs, ou la raison pour laquelle le tableau ne repond pas */
				const f = boite(b, "", 0, 0, 392, 402), w = boite(b, "", 0, 0, 392, 402);
				etiquette(w, "t24 leg c multi", 40, 260, 312, 80, "R\u00e9glez les valeurs plus haut.");
				return { f: new Vu(f), w: new Vu(w, false), refus: new Texte(w, "t28 gras c refus", 40, 150, 312, 90), l: lignes.map((nom, k) => { const y = 62 + k * 56; boite(f, "filet", 20, y, 354, 2); etiquette(f, "t26 leg g", 20, y + 2, 200, 54, nom); return new Texte(f, "t32 gras d", 170, y + 2, 204, 54); }) };
			};
			this.dec = bloc(0, "D\u00e9collage", ["Rotation", "\u00c0 15 m", "Roulage", "Passage 15 m", "Couple au l\u00e2cher"]);
			this.mon = bloc(1, "Mont\u00e9e", ["Vitesse", "Taux", "Pour 1 000 ft", "Couple"]);
			this.att = bloc(2, "Atterrissage", ["Approche", "Toucher", "Roulage", "Passage 15 m", "D\u00e9crochage"]);
			const p = boite(r, "carte", 0, 804, 1220, 60);
			this.source = new Texte(p, "t24 leg c", 10, 0, 1196, 56);
		}
		demarrer() { this.mesurerVent(); }
		/* composante du vent dans l'axe de l'avion, au sol seulement */
		mesurerVent() { const V = this.T.V; this.vent = V.sol > 0.5 ? borner(Math.round(V.vent * Math.cos((V.ventDe - V.capVrai) * Math.PI / 180)), -10, 30) : 0; }
		valeurs() {
			const V = this.T.V, c = this.choix;
			return { masse: c.masse === null ? V.masse : c.masse, alt: c.alt === null ? V.altP : c.alt, temp: c.temp === null ? V.air : c.temp, vent: this.vent, piste: this.piste, separateur: c.separateur === null ? V.separateur > 0.5 : c.separateur };
		}
		maj(V, n) {
			if (n % 2) { return; }
			const C = this.valeurs(), c = this.choix;
			/* recalcul seulement si une condition a change de facon visible */
			const cle = [Math.round(C.masse / 5), Math.round(C.alt / 20), Math.round(C.temp * 2), C.vent, C.piste, C.separateur, U.code, c.masse === null, c.alt === null, c.temp === null].join("/");
			if (cle === this.cle) { return; }
			this.cle = cle;
			const P = performances(C), e = Math.round(P.ecartIsa), dit = x => x === null ? ["du moment", "leg"] : ["choisie", "cyan"];
			this.rMasse.v.mettre(masse(C.masse), "blanc"); this.rMasse.s.mettre(dit(c.masse)[0], dit(c.masse)[1]);
			this.rAlt.v.mettre(milliers(10 * Math.round(C.alt / 10)) + " ft", "blanc"); this.rAlt.s.mettre(dit(c.alt)[0], dit(c.alt)[1]);
			this.rTemp.v.mettre(Math.round(C.temp) + " \u00b0C", "blanc"); this.rTemp.s.mettre((c.temp === null ? "du moment" : "choisie") + ", ISA " + (e < 0 ? "- " : "+ ") + Math.abs(e), dit(c.temp)[1]);
			this.rVent.v.mettre(Math.abs(C.vent) + " kt", "blanc"); this.rVent.s.mettre(C.vent > 0 ? "de face" : C.vent < 0 ? "arri\u00e8re" : "nul", C.vent < 0 ? "ambre" : "leg");
			this.bPiste.mettre("Piste : " + PISTES[C.piste][0].toLowerCase(), C.piste ? "choisi" : "");
			this.bSep.mettre("S\u00e9parateur d'inertie : " + (C.separateur ? "marche" : "arr\u00eat"), C.separateur ? "choisi" : "");
			const remplir = (b, R, v) => { b.f.mettre(!R.refus); b.w.mettre(!!R.refus); if (R.refus) { b.refus.mettre(R.refus, "ambre"); return; } const t = v(R); b.l.forEach((l, i) => l.mettre(t[i], "blanc")); };
			remplir(this.dec, P.decollage, R => [R.vr + " kt", R.v50 + " kt", distance(R.roulage), distance(R.d50), Math.round(R.trq) + " %"]);
			remplir(this.mon, P.montee, R => ["124 kt", milliers(10 * Math.round(R.vz / 10)) + " ft/min", chrono(Math.round(60000 / R.vz)) + " min", "100 %"]);
			remplir(this.att, P.atterrissage, R => [R.vapp + " kt", R.vtoucher + " kt", distance(R.roulage), distance(R.d50), R.vs + " kt"]);
			this.source.mettre("Manuel du TBM 960, tableaux 5.9, 5.10.1 et 5.14, piste plate, freinage maximal sans inversion. Simulation seulement.");
		}
	}
	PagePerfs.cles = ["masse", "altP", "air", "vent", "ventDe", "capVrai", "separateur"];

	/* ---------- 8. Reglages ---------- */
	class PageReglages {
		constructor(r, T) {
			this.T = T;
			const c = carte(r, 0, 0, 1220, 238, "Luminosit\u00e9");
			this.lum = new Texte(c, "t40 gras c", 500, 14, 220, 52);
			new Bouton(c, 20, 92, 130, 116, "reglages-lum-moins", "-", () => this.regler(this.valeur() - 10));
			new Bouton(c, 1066, 92, 130, 116, "reglages-lum-plus", "+", () => this.regler(this.valeur() + 10));
			this.crans = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((i, k) => { const e = boite(c, "cran", 168 + k * 88, 92, 80, 116); e.setAttribute("nom", "reglages-lum-" + i * 10); toucher(e, () => this.regler(i * 10)); return new Etat(e); });

			const u = carte(r, 0, 254, 1220, 262, "Unit\u00e9s");
			this.u = [["Masses et efforts", 1, "Livres (lb)", "Kilos (kg)"], ["Carburant", 2, "Gallons (gal)", "Litres (L)"], ["Distances", 4, "Pieds (ft)", "M\u00e8tres (m)"]].map((q, i) => {
				const x = 20 + i * 400;
				etiquette(u, "t26 leg c", x, 54, 376, 36, q[0]);
				return { bit: q[1], b: [0, 1].map(k => new Bouton(u, x, 98 + k * 76, 376, 68, "reglages-unite-" + q[1] + "-" + k, q[2 + k], () => T.unites(q[1], k))) };
			});

			const a = carte(r, 0, 532, 602, 170, "Tablette");
			new Bouton(a, 20, 60, 274, 86, "reglages-ranger", "Ranger", () => T.ranger());
			new Bouton(a, 306, 60, 274, 86, "reglages-eteindre", "\u00c9teindre l'\u00e9cran", () => T.allumer(false));
			const s = carte(r, 618, 532, 602, 170, "Liaison avec l'avion");
			this.liaison = new Texte(s, "t32 gras c", 20, 58, 560, 44);
			this.detail = new Texte(s, "t24 leg c", 20, 104, 560, 36);
			const b = carte(r, 0, 718, 1220, 146);
			etiquette(b, "t28 gras c", 20, 18, 1178, 40, "Tablette Raystudio pour TBM 960");
			etiquette(b, "t24 leg c", 20, 62, 1178, 32, "\u00c9teinte, un appui sur l'\u00e9cran la rallume. Rang\u00e9e, elle est dans son logement de la planche.");
			etiquette(b, "t24 leg c", 20, 96, 1178, 32, "Pour la simulation seulement.");
		}
		valeur() { const x = this.T.V.lum; return x >= 10 ? 10 * Math.round(Math.min(x, 100) / 10) : REGLAGES.luminosite; }
		regler(x) { x = borner(x, 10, 100); this.T.ecrireTab("TAB_LUM", "lum", x); this.T.eclairer(); this.maj(this.T.V, 0); }
		maj(V, n) {
			if (n % 2) { return; }
			const x = this.valeur(), relie = this.T.relie;
			this.lum.mettre(x + " %", "blanc");
			this.crans.forEach((e, k) => e.mettre(10 * (k + 1) <= x ? "plein" : "vide"));
			this.u.forEach(q => { const k = (U.code & q.bit) > 0 ? 1 : 0; q.b[0].etat.mettre(k ? "" : "choisi"); q.b[1].etat.mettre(k ? "choisi" : ""); });
			this.liaison.mettre(relie ? "SYST\u00c8MES RELI\u00c9S" : "PAS DE DONN\u00c9ES", relie ? "vert" : "ambre");
			this.detail.mettre(relie ? "FADEC, usure et vibrations re\u00e7us" : "Les syst\u00e8mes de l'avion ne r\u00e9pondent pas");
		}
	}
	PageReglages.cles = [];


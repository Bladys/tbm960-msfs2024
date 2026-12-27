
	/* ============================== 8. Page pfd : bandeaux ============================== */

	/* barre horizontale de remplissage, 0 a 1 */
	class Remplissage {
		constructor(parent, classe, x, y, l, h) {
			this.fond = boite(parent, "rail", x, y, l, h);
			this.e = boite(this.fond, classe, 0, 0, l, h);
			this.e.style.transformOrigin = "0 0";
			this.c = new Etat(this.e);
			this.k = -1;
		}
		maj(k, couleur) {
			k = Math.round(borner(k, 0, 1) * 500) / 500;
			if (k !== this.k) { this.k = k; this.e.style.transform = "scale(" + k + ",1)"; }
			this.c.mettre(couleur);
		}
	}

	class BandeauMoteur {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h), ha = 180, hc = 168, hb = (h - ha - hc) / 6;
			this.couple = new JaugeArc(b, 0, 0, l, ha, { jauge: JAUGES.couple, r: 92, cy: 106, epaisseur: 13, index: 26, police: "t44", bas: 34, titre: "COUPLE %" });
			const barre = (i, jauge, titre, decimales) => new JaugeBarre(b, 0, ha + i * hb, l, hb, { jauge: jauge, titre: titre, decimales: decimales });
			this.itt = barre(0, JAUGES.itt, "ITT °C");
			this.ng = barre(1, JAUGES.ng, "Ng %", 1);
			this.np = barre(2, JAUGES.helice, "Hélice tr/min");
			this.debit = barre(3, JAUGES.debit, "Débit gal/h");
			this.huileP = barre(4, JAUGES.huileP, "Huile psi");
			this.huileT = barre(5, JAUGES.huileT, "Huile °C");
			const c = boite(b, "jauge trait", 0, h - hc, l, hc);
			etiquette(c, "t20 leg g", 12, 6, 130, 36, "Carburant");
			this.total = new Texte(c, "t30 gras d", 110, 4, l - 164, 38);
			etiquette(c, "t18 leg g", l - 48, 8, 46, 36, "gal");
			this.niveaux = ["G", "D"].map((lettre, i) => {
				const yy = 48 + i * 34;
				etiquette(c, "t20 leg g", 12, yy, 20, 30, lettre);
				return { r: new Remplissage(c, "plein", 36, yy + 9, l - 100, 12), t: new Texte(c, "t24 gras d", l - 62, yy, 50, 30) };
			});
			etiquette(c, "t20 leg g", 12, 122, 110, 36, "Autonomie");
			this.reste = new Texte(c, "t26 gras d", 110, 121, l - 122, 38);
		}
		rapide(V, M) { this.couple.maj(V.couple, M.couple); }
		maj(V, M) {
			this.itt.maj(V.itt, M.itt);
			this.ng.maj(V.ng, M.ng);
			this.np.maj(Math.round(V.np / 5) * 5, M.np);
		}
		lent(V, S, M) {
			this.debit.maj(V.debit, "blanc");
			this.huileP.maj(V.huileP, M.huileP);
			this.huileT.maj(V.huileT, M.huileT);
			this.total.mettre(String(Math.round(S.utilisable)));
			const q = [V.gauche, V.droite];
			for (let i = 0; i < 2; i++) {
				const c = q[i] <= 9 ? "ambre" : "blanc";
				this.niveaux[i].r.maj(q[i] / RESERVOIR, c);
				this.niveaux[i].t.mettre(String(Math.round(q[i])), c);
			}
			this.reste.mettre(dureeTexte(autonomie(V, S)));
		}
	}

	class VueVolets {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h), g = 28, lb = l - 2 * g;
			etiquette(b, "t18 leg g", 10, 4, 90, 28, "VOLETS");
			this.etat = new Texte(b, "t24 gras d", 78, 2, l - 88, 32);
			this.crans = [0, 10, 34];
			this.x = a => lb * borner(a, 0, 34) / 34;
			boite(b, "f-gris", g, 50, lb, 4);
			this.noms = NOMS_VOLETS.map((nom, i) => {
				const xm = g + this.x(this.crans[i]);
				boite(b, "f-blanc", xm - 1, 46, 3, 12);
				return new Etat(etiquette(b, "t18 gras c", xm - 27, 58, 54, 24, nom));
			});
			this.index = new Mobile(boite(b, "curseur", g - 9, 36, 18, 12));
		}
		maj(V) {
			const i = borner(Math.round(V.voletsIndex), 0, 2), a = V.voletsAngle, pret = Math.abs(a - this.crans[i]) < 0.6;
			this.index.placer(this.x(a), 0);
			this.etat.mettre((pret ? NOMS_VOLETS[i] : "VERS " + NOMS_VOLETS[i]) + (pret ? "  " : " ") + Math.round(a) + "°", pret ? "blanc" : "cyan");
			for (let k = 0; k < 3; k++) { this.noms[k].mettre(k === i ? (pret ? "blanc" : "cyan") : "gris"); }
		}
	}

	class VueTrain {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h);
			etiquette(b, "t18 leg g", 10, 4, 80, 28, "TRAIN");
			this.etat = new Texte(b, "t22 gras g", 10, 32, 112, 30);
			this.levier = new Texte(b, "t18 leg g", 10, 62, 112, 26);
			const jambe = (xx, yy, nom) => new Etat(etiquette(b, "t20 gras c jambe", xx, yy, 46, 38, nom));
			this.av = jambe(l - 104, 8, "AV");
			this.g = jambe(l - 156, 50, "G");
			this.d = jambe(l - 52, 50, "D");
		}
		maj(V, S) {
			const c = p => p > 0.99 ? "vert" : p < 0.01 ? "gris" : "bouge";
			this.av.mettre(c(V.trainAv));
			this.g.mettre(c(V.trainG));
			this.d.mettre(c(V.trainD));
			if (S.trainSorti) { this.etat.mettre("SORTI", "vert"); } else if (S.trainRentre) { this.etat.mettre("RENTRÉ", S.trainManquant ? "ambre" : "blanc"); } else { this.etat.mettre("TRANSIT", "ambre"); }
			this.levier.mettre(V.trainLevier > 0.5 ? "levier bas" : "levier haut");
		}
	}

	class VueTrims {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h), g = 100, lb = l - g - 60;
			etiquette(b, "t18 leg g", 10, 2, l - 20, 26, "COMPENSATEURS");
			this.lignes = [["Tangage", "trimTangage"], ["Lacet", "trimLacet"], ["Roulis", "trimRoulis"]].map((d, i) => {
				const yy = 28 + i * 28, plage = REGLAGES[d[1]], xDe = v => lb * (borner(v, -100, 100) + 100) / 200;
				etiquette(b, "t18 leg g", 10, yy, 88, 26, d[0]);
				boite(b, "f-gris", g, yy + 12, lb, 3);
				boite(b, "f-vert", g + xDe(plage[0]), yy + 9, xDe(plage[1]) - xDe(plage[0]), 9);
				boite(b, "f-blanc", g + lb / 2 - 1, yy + 4, 2, 19);
				return {
					cle: d[1], plage: plage, x: xDe,
					index: new Mobile(boite(b, "reglette", g - 4, yy + 2, 8, 23)),
					t: new Texte(b, "t18 gras d", l - 56, yy, 46, 26)
				};
			});
		}
		maj(V, S) {
			for (let i = 0; i < 3; i++) {
				const r = this.lignes[i], v = V[r.cle];
				r.index.placer(r.x(v), 0);
				r.t.mettre((v > 0.5 ? "+" : "") + (Math.round(v) || 0), S.sol && !dans(v, r.plage) ? "ambre" : "blanc");
			}
		}
	}

	class VueFreins {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h);
			etiquette(b, "t18 leg g", 10, 5, 140, 28, "FREIN DE PARC");
			this.parc = new Texte(b, "t20 gras c etiquette", l - 92, 4, 82, 30);
			etiquette(b, "t18 leg g", 10, 37, 84, 26, "PÉDALES");
			const lb = Math.floor((l - 96 - 10 - 2 * 20 - 8) / 2);
			this.g = new Remplissage(b, "plein", 116, 44, lb, 12);
			etiquette(b, "t18 leg g", 98, 37, 18, 26, "G");
			this.d = new Remplissage(b, "plein", 116 + lb + 28, 44, lb, 12);
			etiquette(b, "t18 leg g", 116 + lb + 10, 37, 18, 26, "D");
			etiquette(b, "t18 leg g", 10, 64, 130, 26, "AÉROFREINS");
			etiquette(b, "t18 leg d", 140, 64, l - 150, 26, "aucun");
		}
		maj(V) {
			this.parc.mettre(V.freinParc > 0.5 ? "SERRÉ" : "LIBRE", V.freinParc > 0.5 ? "rouge" : "gris");
			this.g.maj(V.freinG / 100, "blanc");
			this.d.maj(V.freinD / 100, "blanc");
		}
	}

	class VueCourant {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h);
			const ligne = (yy, nom) => {
				etiquette(b, "t18 leg g", 10, yy, 74, 34, nom);
				etiquette(b, "t18 leg g", l - 112, yy, 20, 34, "V");
				etiquette(b, "t18 leg g", l - 24, yy, 20, 34, "A");
				return { v: new Texte(b, "t24 gras d", 76, yy, l - 192, 34), a: new Texte(b, "t24 gras d", l - 92, yy, 64, 34) };
			};
			this.batterie = ligne(5, "BATT.");
			this.gene = ligne(42, "GÉNÉ.");
		}
		maj(V, S) {
			this.batterie.v.mettre(fixe(S.battV, 1), V.battOk < 0.5 || S.battV < 22 ? "ambre" : "blanc");
			this.batterie.a.mettre(String(Math.round(V.battA) || 0), Math.abs(V.battA) > 50 ? "ambre" : "blanc");
			const ok = V.geneOk > 0.5 && V.geneInter > 0.5 && V.geneV >= 27;
			this.gene.v.mettre(fixe(V.geneV, 1), ok ? "vert" : "ambre");
			this.gene.a.mettre(String(Math.round(V.geneA) || 0), V.geneA > 300 ? "rouge" : "blanc");
		}
	}

	/* nom de la premiere ouverture non fermee */
	function etatPortes(V) {
		const o = [];
		if (V.porteCabine > 0.01) { o.push("CABINE"); }
		if (V.portePilote > 0.01) { o.push("PILOTE"); }
		if (V.issue > 0.01) { o.push("ISSUE"); }
		const grave = o.length > 0;
		if (V.coffre > 0.01) { o.push("SOUTE"); }
		return { texte: o.length === 0 ? "FERMÉES" : o.length === 1 ? o[0] : o.length + " OUVERTES", couleur: grave ? "rouge" : o.length ? "ambre" : "blanc" };
	}

	class VueAlarmes {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h), pas = 32;
			this.n = Math.floor((h - 8) / pas);
			this.lignes = [];
			for (let i = 0; i < this.n; i++) { this.lignes.push(new Texte(b, "t20 gras g alarme", 5, 4 + i * pas, l - 12, pas - 2)); }
			this.vide = etiquette(b, "t20 leg c", 5, 4, l - 12, 30, "AUCUNE ALARME");
			this.cle = null;
		}
		maj(actives, horloge) {
			let cle = "", neuves = false;
			for (let i = 0; i < actives.length; i++) { cle += actives[i].a.texte + "|"; if (actives[i].a.n === 3 && actives[i].age < 4) { neuves = true; } }
			/* une alarme rouge clignote quatre secondes, puis reste fixe */
			const phase = neuves && Math.floor(horloge * 3) % 2 === 0;
			if (cle === this.cle && phase === this.phase) { return; }
			this.cle = cle;
			this.phase = phase;
			this.vide.style.visibility = actives.length ? "hidden" : "inherit";
			for (let i = 0; i < this.n; i++) {
				const s = actives[i], l = this.lignes[i];
				if (!s) { l.mettre("", "vide"); continue; }
				if (i === this.n - 1 && actives.length > this.n) { l.mettre("+ " + (actives.length - i) + " AUTRES", "blanc"); continue; }
				l.mettre(s.a.texte, s.a.n === 3 ? (phase && s.age < 4 ? "eclat" : "rouge") : s.a.n === 2 ? "ambre" : "blanc");
			}
		}
	}

	class PagePfd {
		constructor(racine, L, H) {
			const G = 232, D = 262, J = 6, xc = G + J, lc = L - G - D - 2 * J, bas = 306, hv = H - bas - J;
			this.bandeauMoteur = new BandeauMoteur(racine, 0, 0, G, H);

			const lV = 118, lA = 126, lZ = 68, j = 3, lH = lc - lV - lA - lZ - 3 * j;
			this.vitesse = new RubanVitesse(racine, xc, 0, lV, hv);
			this.horizon = new Horizon(racine, xc + lV + j, 0, lH, hv);
			this.altitude = new RubanAltitude(racine, xc + lV + lH + 2 * j, 0, lA, hv);
			this.vario = new Variometre(racine, xc + lc - lZ, 0, lZ, hv);

			const yb = hv + J, lg = 220, ld = 236;
			this.navigation = new BlocNavigation(racine, xc, yb, lg, bas);
			this.rose = new Rose(racine, xc + lg + J, yb, lc - lg - ld - 2 * J, bas);
			this.calage = new BlocCalage(racine, xc + lc - ld, yb, ld, bas);

			const xd = L - D, h = [84, 98, 114, 94, 82, 42], e = 4;
			const ha = H - h.reduce((a, b) => a + b, 0) - 6 * e;
			let y = ha + e;
			const suivant = i => { const v = y; y += h[i] + e; return v; };
			this.vueAlarmes = new VueAlarmes(racine, xd, 0, D, ha);
			this.volets = new VueVolets(racine, xd, suivant(0), D, h[0]);
			this.train = new VueTrain(racine, xd, suivant(1), D, h[1]);
			this.trims = new VueTrims(racine, xd, suivant(2), D, h[2]);
			this.freins = new VueFreins(racine, xd, suivant(3), D, h[3]);
			this.courant = new VueCourant(racine, xd, suivant(4), D, h[4]);
			const p = boite(racine, "bloc", xd, suivant(5), D, h[5]);
			etiquette(p, "t18 leg g", 10, 0, 90, 40, "PORTES");
			this.portes = new Texte(p, "t20 gras d", 96, 0, D - 108, 40);

			this.alarmes = new SuiviAlarmes();
			this.cumul = 0;
		}
		static variables(l) {
			l.ajouter("tangage", "PLANE PITCH DEGREES", "degrees", 1, -1);     /* le simulateur compte + vers le bas */
			l.ajouter("roulis", "PLANE BANK DEGREES", "degrees", 1, -1);       /* le simulateur compte + a gauche */
			l.ajouter("altitude", "INDICATED ALTITUDE:1", "feet", 1);
			l.ajouter("cap", "PLANE HEADING DEGREES MAGNETIC", "degrees", 1);
			variablesCommunes(l);
			l.ajouter("bille", "TURN COORDINATOR BALL", "number", 2);
			l.ajouter("g", "G FORCE", "gforce", 5);
			l.ajouter("tas", "AIRSPEED TRUE", "knots", 10);
			l.ajouter("route", "GPS GROUND MAGNETIC TRACK", "degrees", 5);
			l.ajouter("declinaison", "MAGVAR", "degrees", 10);
			l.ajouter("vent", "AMBIENT WIND VELOCITY", "knots", 10);
			l.ajouter("ventDe", "AMBIENT WIND DIRECTION", "degrees", 10);
			l.ajouter("air", "AMBIENT TEMPERATURE", "celsius", 10);
			l.ajouter("decrochage", "STALL WARNING", "bool", 5);
		}
		maj(I, dt) {
			const V = I.V, S = I.situation, M = I.moteur, n = I.image;
			/* a chaque image : ce que l'oeil suit */
			this.horizon.rapide(V);
			this.vitesse.rapide(V, dt);
			this.altitude.rapide(V);
			this.rose.rapide(V);
			this.cumul += dt;
			/* le reste est partage entre dix images */
			switch (n % 10) {
				case 0: case 5:
					S.maj(V);
					M.maj(V, this.cumul);
					this.alarmes.maj(V, S, M, this.cumul);
					this.cumul = 0;
					break;
				case 1: case 6: {
					const a = this.alarmes.actives;
					let grand = null;
					for (let i = 0; i < a.length && !grand; i++) { grand = a[i].a.bandeau || null; }
					this.horizon.alarme(grand);
					this.vueAlarmes.maj(a, I.horloge);
					break;
				}
				case 2: case 7:
					this.bandeauMoteur.maj(V, M);
					this.volets.maj(V);
					break;
				case 3:
					this.bandeauMoteur.lent(V, S, M);
					this.vitesse.placerRepere("r", S.vr, S.sol);
					this.vitesse.placerRepere("y", VITESSES.vy, true);
					this.vitesse.placerRepere("a", S.approche, !S.sol);
					break;
				case 4:
					this.navigation.maj(V, S);
					this.freins.maj(V);
					break;
				case 8: {
					this.trims.maj(V, S);
					this.courant.maj(V, S);
					const p = etatPortes(V);
					this.portes.mettre(p.texte, p.couleur);
					break;
				}
				default:
					this.calage.maj(V);
					this.freins.maj(V);
			}
			if (n % 2 === 0) {
				this.horizon.lent(V, V.voletsAngle > 1);
				this.vitesse.lent(V, S, V.g);
				this.rose.lent(V);
			} else {
				this.vario.maj(V);
				this.bandeauMoteur.rapide(V, M);
				if (n % 5 === 0) { this.train.maj(V, S); }
			}
		}
		evenement(nom) {
			if (nom === "BARO_PLUS") { this.calage.regler("KOHLSMAN_INC"); }
			else if (nom === "BARO_MOINS") { this.calage.regler("KOHLSMAN_DEC"); }
			else if (nom === "BARO_STD") { this.calage.standard(); }
		}
	}

	/* ============================== 9. Page mfd ============================== */

	class Reservoir {
		constructor(parent, x, y, l, h, nom) {
			etiquette(parent, "t18 leg c", x, y, l, 26, nom);
			const c = boite(parent, "cuve", x, y + 28, l, h);
			this.h = h - 4;
			this.niveau = boite(c, "plein", 0, 0, l - 4, this.h);
			this.niveau.style.transformOrigin = "0 100%";
			this.c = new Etat(this.niveau);
			for (let i = 1; i < 4; i++) { boite(c, "f-noir", 0, Math.round(this.h * i / 4), l - 4, 2); }
			this.t = new Texte(parent, "t30 gras c", x - 10, y + h + 32, l + 20, 38);
			this.k = -1;
		}
		maj(q) {
			const k = Math.round(borner(q / RESERVOIR, 0, 1) * 500) / 500, c = q <= 9 ? "ambre" : "blanc";
			if (k !== this.k) { this.k = k; this.niveau.style.transform = "scale(1," + k + ")"; }
			this.c.mettre(c);
			this.t.mettre(fixe(q, 1), c);
		}
	}

	class BlocListes {
		constructor(parent, x, y, l, h, page) {
			const b = boite(parent, "bloc", x, y, l, h);
			this.page = page;
			this.auto = true;
			this.n = 0;
			this.coches = LISTES.map(a => a.points.map(() => ({ vu: false, main: false })));
			const fleche = (xx, d, action) => {
				const e = boite(b, "bouton", xx, 7, 56, 50), s = dessin(e, 52, 46);
				forme(s, "path", "chevron", { d: d });
				e.addEventListener("click", action);
			};
			fleche(7, "M32 10L18 23L32 36", () => this.changer(-1));
			fleche(l - 65, "M20 10L34 23L20 36", () => this.changer(1));
			this.titre = new Texte(b, "t26 gras c", 66, 6, l - 134, 34);
			this.rang = new Texte(b, "t18 leg c", 66, 36, l - 134, 24);
			boite(b, "filet", 0, 63, l, 1);
			this.nb = 12;
			this.pas = Math.min(60, Math.floor((h - 66 - 66) / this.nb));
			this.lignes = [];
			for (let i = 0; i < this.nb; i++) {
				const e = boite(b, "point", 4, 66 + i * this.pas, l - 10, this.pas - 2), yc = Math.floor((this.pas - 2) / 2);
				const s = dessin(e, 34, 34);
				s.style.left = "6px";
				s.style.top = yc - 17 + "px";
				forme(s, "rect", "case", { x: 3, y: 3, width: 28, height: 28, rx: 3 });
				forme(s, "circle", "rond", { cx: 17, cy: 17, r: 13 });
				forme(s, "path", "coche", { d: "M8 17L15 25L28 8" });
				const o = {
					e: e, c: new Etat(e), y: 66 + i * this.pas, v: true,
					t: new Texte(e, "t22 g", 48, 0, l - 70, this.pas - 2),
					a: new Texte(e, "t20 gras d", 48, 0, l - 70, this.pas - 2)
				};
				e.addEventListener("click", () => this.cocher(i));
				this.lignes.push(o);
			}
			this.note = boite(b, "txt t20 note", 16, 0, l - 36, 130);
			boite(b, "filet", 0, h - 64, l, 1);
			const a = etiquette(b, "t22 gras c bouton", 8, h - 57, 104, 48, "AUTO");
			a.style.lineHeight = "44px";
			a.addEventListener("click", () => { this.auto = !this.auto; this.peindre(); });
			this.boutonAuto = new Etat(a);
			this.bilan = new Texte(b, "t24 gras d", 124, h - 57, l - 142, 48);
			this.courante = -1;
			this.peindre();
		}
		changer(d) { this.auto = false; this.n = reste(this.n + d, LISTES.length); this.peindre(); }
		cocher(i) {
			const p = LISTES[this.n].points[i];
			if (!p) { return; }
			const c = this.coches[this.n][i];
			c.main = !c.main;
			this.peindre();
		}
		/* coche le premier point qui attend le pilote */
		cocherSuivant() {
			const l = LISTES[this.n].points;
			for (let i = 0; i < l.length; i++) { if (!l[i].ok && !this.coches[this.n][i].main) { this.cocher(i); return; } }
		}
		effacer() { this.coches.forEach(l => l.forEach(c => { c.vu = false; c.main = false; })); }
		phase(n) { if (this.auto && n !== this.n) { this.n = n; this.peindre(); } }
		/* change de liste : seuls les textes changent, aucun element n'est cree */
		peindre() {
			const l = LISTES[this.n];
			this.boutonAuto.mettre(this.auto ? "actif" : "repos");
			this.titre.mettre(l.nom);
			this.rang.mettre("LISTE " + (this.n + 1) + " / " + LISTES.length);
			for (let i = 0; i < this.nb; i++) {
				const p = l.points[i], o = this.lignes[i];
				if (!!p !== o.v) { o.v = !!p; o.e.style.visibility = p ? "inherit" : "hidden"; }
				if (p) { o.t.mettre(p.t); }
			}
			this.note.style.visibility = l.note ? "inherit" : "hidden";
			if (l.note) { this.note.textContent = l.note; this.note.style.top = 66 + l.points.length * this.pas + 12 + "px"; }
			this.maj();
		}
		maj() {
			const I = this.page.I, l = LISTES[this.n], c = this.coches[this.n];
			if (!I) { return; }
			/* le point mis en avant est le premier que l'avion attend encore ; ceux que seul le pilote
			   peut dire ne passent devant que lorsqu'il ne reste qu'eux */
			let faits = 0, suiteAuto = -1, suiteMain = -1;
			for (let i = 0; i < l.points.length; i++) {
				const p = l.points[i], o = this.lignes[i];
				o.a.mettre(typeof p.v === "function" ? p.v(I.V, I.situation, this.page.phase) : p.v);
				let fait = c[i].main;
				if (p.ok) {
					const oui = !!p.ok(I.V, I.situation, this.page.phase, I.moteur);
					if (oui && p.retenu) { c[i].vu = true; }
					fait = fait || oui || c[i].vu;
				}
				o.fait = fait;
				if (fait) { faits++; } else if (p.ok) { if (suiteAuto < 0) { suiteAuto = i; } } else if (suiteMain < 0) { suiteMain = i; }
			}
			const suite = suiteAuto >= 0 ? suiteAuto : suiteMain;
			for (let i = 0; i < l.points.length; i++) {
				const o = this.lignes[i];
				o.c.mettre((l.points[i].ok ? "auto" : "main") + (o.fait ? "-fait" : i === suite ? "-suite" : "-attente"));
			}
			this.bilan.mettre(faits === l.points.length ? "TERMINÉE" : faits + " / " + l.points.length, faits === l.points.length ? "vert" : "blanc");
		}
	}

	class PageMfd {
		constructor(racine, L, H) {
			const J = 6, lm = 476, ll = 430 + Math.round(Math.max(0, L - 1280) * 0.4), ls = L - lm - ll - 2 * J;
			this.phase = new SuiviPhase();
			this.I = null;

			/* ---- moteur ---- */
			const m = boite(racine, "bloc", 0, 0, lm, H), ha = 206, d = lm / 2;
			const rond = (x, y, jauge, titre, reperes, decimales, autre) => new JaugeArc(m, x, y, d, ha, {
				jauge: jauge, autre: autre, r: 82, cy: 120, epaisseur: 13, index: 18, police: decimales ? "t36" : "t40", bas: 40, titre: titre, reperes: reperes, decimales: decimales
			});
			this.couple = rond(0, 0, JAUGES.couple, "COUPLE %", [[0, 50, 100]]);
			this.itt = rond(d, 0, JAUGES.itt, "ITT °C", [[400, 600, 850], [400, 600, 850]], 0, JAUGES.ittDemarrage);
			this.ng = rond(0, ha, JAUGES.ng, "Ng %", [[0, 50, 90]], 1);
			this.np = rond(d, ha, JAUGES.helice, "HÉLICE tr/min", [[0, 500, 1000, 1500]]);
			const hb = 84, yb = 2 * ha + 6;
			this.huileP = new JaugeBarre(m, 0, yb, d, hb, { jauge: JAUGES.huileP, titre: "Huile psi" });
			this.huileT = new JaugeBarre(m, d, yb, d, hb, { jauge: JAUGES.huileT, titre: "Huile °C" });
			this.debit = new JaugeBarre(m, 0, yb + hb, d, hb, { jauge: JAUGES.debit, titre: "Débit gal/h", decimales: 1 });
			this.manette = new JaugeBarre(m, d, yb + hb, d, hb, { jauge: { min: 0, max: 100, zones: [[0, 100, "gris"]] }, titre: "Manette %" });
			const ye = yb + 2 * hb, he = H - ye;
			const etat = boite(m, "jauge trait", 0, ye, lm - 2, he - 2), pas = Math.floor((he - 60) / 4);
			this.marche = new Texte(etat, "t30 gras c", 10, 8, lm - 22, 44);
			const paire = (i, nom) => {
				const x = i % 2 === 0 ? 14 : d + 8, y = 56 + (i >> 1) * pas;
				etiquette(etat, "t20 leg g", x, y, 130, pas, nom);
				return new Texte(etat, "t20 gras d", x + 100, y, d - 124, pas);
			};
			this.demarreur = paire(0, "Démarreur");
			this.allumage = paire(1, "Allumage");
			this.pompe = paire(2, "Pompe aux.");
			this.robinet = paire(3, "Robinet");
			this.separateur = paire(4, "Séparateur");
			this.debitLb = paire(5, "Débit");
			this.phaseTexte = paire(6, "Phase");
			this.masse = paire(7, "Masse");

			/* ---- carburant ---- */
			const x = lm + J, hc = 398, c = boite(racine, "bloc", x, 0, ls, hc);
			etiquette(c, "t18 leg g", 12, 6, 140, 28, "CARBURANT");
			this.selecteur = new Texte(c, "t18 gras d", 140, 6, ls - 154, 28);
			this.reservoirs = [new Reservoir(c, 22, 38, 92, 150, "GAUCHE"), new Reservoir(c, ls - 116, 38, 92, 150, "DROIT")];
			const xm = 118, lt = ls - 238;
			etiquette(c, "t18 leg c", xm, 62, lt, 26, "TOTAL");
			this.total = new Texte(c, "t44 gras c", xm - 4, 86, lt + 8, 54);
			etiquette(c, "t18 leg c", xm, 138, lt, 24, "US gal");
			this.litres = new Texte(c, "t20 c", xm - 4, 164, lt + 8, 28);
			boite(c, "filet", 10, 266, ls - 20, 1);
			const ligneC = (i, nom) => {
				etiquette(c, "t20 leg g", 14, 272 + i * 40, 150, 40, nom);
				return new Texte(c, "t28 gras d", 140, 272 + i * 40, ls - 156, 40);
			};
			this.ecartTexte = ligneC(0, "Écart G / D");
			this.autonomieTexte = ligneC(1, "Autonomie");
			this.distance = ligneC(2, "Distance");

			/* ---- systemes ---- */
			const s = boite(racine, "bloc", x, hc + J, ls, H - hc - J), hs = H - hc - J - 34, n = 10, ps = Math.floor(hs / n);
			etiquette(s, "t18 leg g", 12, 6, 160, 26, "SYSTÈMES");
			const ligneS = (i, nom, l1) => {
				etiquette(s, "t20 leg g", 14, 32 + i * ps, l1 || 180, ps, nom);
				return new Texte(s, "t22 gras d", 120, 32 + i * ps, ls - 136, ps);
			};
			this.batterie = ligneS(0, "Batterie");
			this.gene = ligneS(1, "Génératrice");
			this.barre = ligneS(2, "Barre");
			this.parc = ligneS(3, "Groupe de parc");
			this.portes = ligneS(4, "Portes");
			this.volets = ligneS(5, "Volets");
			this.train = ligneS(6, "Train");
			this.pitot = ligneS(7, "Pitot chauffé");
			this.air = ligneS(8, "Air extérieur");
			const yf = 32 + 9 * ps;
			this.feux = [["NAV", "feuxNav"], ["ÉCLATS", "eclats"], ["ATT.", "phares"], ["ROUL.", "phareRoulage"]].map((f, i) => {
				const lf = (ls - 24) / 4;
				const e = etiquette(s, "t18 gras c feu", 10 + i * lf, yf + 2, lf - 5, ps - 6, f[0]);
				return { cle: f[1], e: new Etat(e) };
			});

			this.listes = new BlocListes(racine, L - ll, 0, ll, H, this);
			this.cumul = 0;
		}
		static variables(l) {
			variablesCommunes(l);
			l.ajouter("tangage", "PLANE PITCH DEGREES", "degrees", 10, -1);
			l.ajouter("qnh", "SEA LEVEL PRESSURE", "millibars", 10);
			l.ajouter("air", "AMBIENT TEMPERATURE", "celsius", 10);
			l.ajouter("selecteur", "FUELSYSTEM JUNCTION SETTING:1", "number", 10);
			l.ajouter("separateur", "ENG ANTI ICE:1", "bool", 10);
			l.ajouter("pitot", "PITOT HEAT", "bool", 10);
			l.ajouter("feuxNav", "LIGHT NAV", "bool", 10);
			l.ajouter("eclats", "LIGHT STROBE", "bool", 10);
			l.ajouter("phares", "LIGHT LANDING", "bool", 10);
			l.ajouter("phareRoulage", "LIGHT TAXI", "bool", 10);
			l.ajouter("roueAv", "GEAR CENTER STEER ANGLE PCT", "percent over 100", 5);
		}
		demarrer(I) { this.I = I; this.listes.effacer(); this.listes.peindre(); }
		maj(I, dt) {
			const V = I.V, S = I.situation, M = I.moteur, n = I.image, oui = (t, v, a, b, ca, cb) => t.mettre(v ? a : b, v ? ca : cb);
			this.cumul += dt;
			if (n % 2 === 0) {
				this.couple.maj(V.couple, M.couple);
				this.ng.maj(V.ng, M.ng);
			} else {
				this.itt.maj(V.itt, M.itt, M.demarrage && V.ng > 1 ? 1 : 0);
				this.np.maj(Math.round(V.np / 5) * 5, M.np);
			}
			switch (n % 10) {
				case 0: case 5:
					S.maj(V);
					M.maj(V, this.cumul);
					this.phase.maj(V, S, M, this.cumul);
					this.cumul = 0;
					this.listes.phase(this.phase.n);
					break;
				case 1:
					this.huileP.maj(V.huileP, M.huileP);
					this.huileT.maj(V.huileT, M.huileT);
					this.debit.maj(V.debit, "blanc");
					this.manette.maj(V.manette, "blanc");
					break;
				case 2: case 7:
					this.listes.maj();
					break;
				case 3:
					this.marche.mettre(M.tourne ? "MOTEUR EN MARCHE" : V.demarreur > 0.5 || (V.combustion > 0.5 && S.sol) ? "DÉMARRAGE" : "MOTEUR ARRÊTÉ", M.tourne ? "vert" : V.demarreur > 0.5 || (V.combustion > 0.5 && S.sol) ? "cyan" : S.sol ? "blanc" : "rouge");
					oui(this.demarreur, V.demarreur > 0.5, "MARCHE", "ARRÊT", "cyan", "blanc");
					oui(this.allumage, V.allumage > 0.5, "MARCHE", "ARRÊT", "ambre", "blanc");
					oui(this.pompe, V.pompe > 0.5, "MARCHE", "ARRÊT", "ambre", "blanc");
					oui(this.robinet, V.robinet > 0.5, "OUVERT", "FERMÉ", "vert", "rouge");
					oui(this.separateur, V.separateur > 0.5, "MARCHE", "ARRÊT", "vert", "blanc");
					this.debitLb.mettre(milliers(V.debit * 6.7) + " lb/h", "blanc");
					this.phaseTexte.mettre(["PARKING", "DÉMARR.", "ROULAGE", "DÉCOLL.", "EN VOL", "APPROCHE", "ATTERR.", "ARRIVÉE"][this.phase.n], "blanc");
					this.masse.mettre(milliers(Math.round(V.masse / 10) * 10) + " lb", V.masse > 7615 ? "ambre" : "blanc");
					break;
				case 4: {
					this.reservoirs[0].maj(V.gauche);
					this.reservoirs[1].maj(V.droite);
					this.total.mettre(String(Math.round(S.utilisable)));
					this.litres.mettre(milliers(S.utilisable * LITRES) + " l");
					const q = Math.round(V.selecteur);
					this.selecteur.mettre(V.robinet < 0.5 ? "COUPÉ" : q === 2 ? "SUR GAUCHE" : q === 3 ? "SUR DROIT" : "SUR LES DEUX", V.robinet < 0.5 ? "rouge" : "blanc");
					this.ecartTexte.mettre(fixe(S.ecartCarburant, 1) + " gal", S.ecartCarburant > 15 ? "ambre" : "blanc");
					const a = autonomie(V, S);
					this.autonomieTexte.mettre(dureeTexte(a), a >= 0 && a < 0.75 ? "ambre" : "blanc");
					this.distance.mettre(a >= 0 && V.vsol > 50 ? milliers(Math.round(a * V.vsol / 5) * 5) + " NM" : "- -", "blanc");
					break;
				}
				case 6: {
					this.batterie.mettre(fixe(S.battV, 1) + " V   " + (Math.round(V.battA) || 0) + " A", V.battOk < 0.5 ? "ambre" : "blanc");
					const ok = V.geneOk > 0.5 && V.geneInter > 0.5 && V.geneV >= 27;
					this.gene.mettre(fixe(V.geneV, 1) + " V   " + (Math.round(V.geneA) || 0) + " A", ok ? "vert" : "ambre");
					this.barre.mettre(fixe(V.busV, 1) + " V", V.busV < 26 ? "ambre" : "blanc");
					this.parc.mettre(V.parcOk > 0.5 ? "BRANCHÉ" : "NON", V.parcOk > 0.5 ? "cyan" : "blanc");
					const p = etatPortes(V);
					this.portes.mettre(p.texte, p.couleur);
					break;
				}
				case 8: {
					const i = borner(Math.round(V.voletsIndex), 0, 2);
					this.volets.mettre(NOMS_VOLETS[i] + "   " + Math.round(V.voletsAngle) + "°", "blanc");
					if (S.trainSorti) { this.train.mettre("SORTI", "vert"); } else { this.train.mettre(S.trainRentre ? "RENTRÉ" : "TRANSIT", S.trainRentre ? "blanc" : "ambre"); }
					oui(this.pitot, V.pitot > 0.5, "MARCHE", "ARRÊT", "vert", "blanc");
					this.air.mettre((Math.round(V.air) || 0) + " °C", "blanc");
					for (let k = 0; k < this.feux.length; k++) { this.feux[k].e.mettre(V[this.feux[k].cle] > 0.5 ? "vert" : "gris"); }
					break;
				}
			}
		}
		evenement(nom) {
			if (nom === "LISTE_SUIVANTE") { this.listes.changer(1); }
			else if (nom === "LISTE_PRECEDENTE") { this.listes.changer(-1); }
			else if (nom === "LISTE_COCHER") { this.listes.cocherSuivant(); }
			else if (nom === "LISTE_AUTO") { this.listes.auto = true; this.listes.phase(this.phase.n); this.listes.peindre(); }
		}
	}

	/* ============================== 10. Instrument ============================== */

	class Tbm960Ecran extends BaseInstrument {
		constructor() {
			super();
			this.page = null;
			this.image = 0;
			this.horloge = 0;
			this.allume = null;
			this.taille = "";
			this.defauts = {};
		}
		get templateID() { return "TBM960_ECRAN"; }
		get isInteractive() { return true; }

		connectedCallback() {
			super.connectedCallback();
			const adresse = String(this.getAttribute("url") || this.getAttribute("Url") || window.location.search || "");
			const lire = nom => { const r = new RegExp("[?&]" + nom + "=([^&]*)", "i").exec(adresse); return r ? r[1].toLowerCase() : ""; };
			let page = lire("page");
			if (page !== "pfd" && page !== "mfd") {
				/* sans parametre page : le rang de l'ecran decide */
				page = lire("index") === "2" ? "mfd" : "pfd";
			}
			this.nomPage = page;
			this.alimentation = lire("alim") || REGLAGES.alimentation;
			this.racine = this.querySelector("#Ecran");
			this.courant = this.querySelector("#Electricity");
			this.racine.style.display = "none";     /* noir jusqu'a la premiere reponse du circuit */
			this.lecteur = new Lecteur();
			this.V = this.lecteur.v;
			(page === "mfd" ? PageMfd : PagePfd).variables(this.lecteur);
			this.situation = new Situation();
			this.moteur = new SuiviMoteur();
			this.temperature = new TemperatureTurbine();
			this.V.itt = 0;
			this.construire();
		}

		/* dessine la page a la taille de l'ecran : jamais moins de 1280 x 800 unites, le reste est donne au centre */
		construire() {
			const cadre = this.getBoundingClientRect();
			let l = cadre.width, h = cadre.height;
			if (l < 50 || h < 50) { l = window.innerWidth || 1280; h = window.innerHeight || 800; }
			const taille = Math.round(l) + "x" + Math.round(h);
			if (taille === this.taille) { return; }
			this.taille = taille;
			const k = Math.min(l / 1280, h / 800), L = Math.round(l / k), H = Math.round(h / k), r = this.racine;
			while (r.firstChild) { r.removeChild(r.firstChild); }
			r.style.width = L + "px";
			r.style.height = H + "px";
			r.style.transform = Math.abs(k - 1) < 0.001 ? "none" : "scale(" + k + ")";
			this.page = this.nomPage === "mfd" ? new PageMfd(r, L, H) : new PagePfd(r, L, H);
			if (this.page.demarrer) { this.page.demarrer(this); }
		}

		Init() { super.Init(); }

		/* Regle de courant : alim=non, toujours allume ; sinon la balise Electric de panel.xml s'il y en a une, que le
		   socle du jeu traduit dans l'attribut state ; sinon le circuit d'avionique de systems.cfg. Sans panel.xml on
		   n'ecoute pas l'attribut state : la regle par defaut du socle n'est pas documentee et pourrait laisser l'ecran noir. */
		sousTension() {
			if (this.alimentation === "non") { return true; }
			const x = this.instrumentXmlConfig;
			if (this.courant && (this.electricalLogic || x && x.getElementsByTagName("Electric").length > 0)) { return this.courant.getAttribute("state") !== "off"; }
			if (this.alimentation === "bus") { return Number(SimVar.GetSimVarValue("ELECTRICAL BUS VOLTAGE:1", "volts")) >= REGLAGES.tensionMini; }
			return Number(SimVar.GetSimVarValue("CIRCUIT AVIONICS ON:1", "bool")) > 0.5;
		}

		Update() {
			super.Update();
			try {
				this.actualiser();
			} catch (e) {
				/* une panne ne doit ni figer les autres ecrans ni remplir le journal */
				const m = String(e);
				if (!this.defauts[m]) { this.defauts[m] = true; console.error("TBM960_Ecran : " + m + "\n" + (e.stack || "")); }
			}
		}

		actualiser() {
			if (!this.page) { return; }
			const t = window.performance && performance.now ? performance.now() : Date.now();
			const dt = this.dernier === undefined ? 0 : borner((t - this.dernier) / 1000, 0, 0.5);
			this.dernier = t;
			this.horloge += dt;
			const n = this.image++;
			if (n % 10 === 0 || this.allume === null) {
				const oui = this.sousTension();
				if (oui !== this.allume) {
					this.allume = oui;
					this.racine.style.display = oui ? "block" : "none";
					if (oui) { this.construire(); this.lecteur.lire(true); this.temperature.raz(); this.tout = 10; if (this.page.demarrer) { this.page.demarrer(this); } }
				}
			}
			/* ecran eteint : une seule lecture toutes les dix images */
			if (!this.allume) { return; }
			if (n % 60 === 0) { this.construire(); }
			this.lecteur.lire(false);
			this.V.itt = this.temperature.maj(this.V, dt);
			this.page.maj(this, dt);
			/* a l'allumage, dix passes d'un coup : aucun chiffre vide */
			while (this.tout > 0) { this.tout--; this.image++; this.page.maj(this, 0); }
		}

		/* evenements H: envoyes par des boutons du poste, par exemple (>H:TBM960_ECRAN_BARO_PLUS) */
		onInteractionEvent(args) {
			const nom = String(args && args[0] || "");
			if (nom.indexOf("TBM960_ECRAN_") === 0 && this.page) { this.page.evenement(nom.substring(13)); }
		}
	}

	/* acces aux calculs pour la page d'essai */
	Tbm960Ecran.outils = {
		REGLAGES: REGLAGES, VITESSES: VITESSES, TABLE_VR: TABLE_VR, TABLE_APPROCHE: TABLE_APPROCHE, TABLE_DECROCHAGE: TABLE_DECROCHAGE,
		ALARMES: ALARMES, LISTES: LISTES, TemperatureTurbine: TemperatureTurbine, interpoler: interpoler, milliers: milliers, capTexte: capTexte, ecart: ecart, dureeTexte: dureeTexte
	};

	registerInstrument("tbm960-ecran", Tbm960Ecran);
})();

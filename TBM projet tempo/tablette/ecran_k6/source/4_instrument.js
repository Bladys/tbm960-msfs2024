	/* ============================== 11. Instrument ============================== */

	const PAGES = [
		{ nom: "Home", titre: "Airplane status", classe: PageAccueil, i: "M22 3L26 14L42 23V27L26 23L25 35L31 39V42L22 40L13 42V39L19 35L18 23L2 27V23L18 14Z" },
		{ nom: "Flight", titre: "Flight plan", classe: PageVol, i: "M5 35a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M31 9a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M13 35H27A7 7 0 0 0 27 21H17A6 6 0 0 1 17 9H31" },
		{ nom: "Engine", titre: "Engine and FADEC", classe: PageMoteurs, i: "M7 34A18 18 0 1 1 37 34M22 25L32 13M20 25a2 2 0 1 0 4 0a2 2 0 1 0 -4 0" },
		{ nom: "Weight", titre: "Fuel and weight", classe: PageMasse, i: "M22 4C30 16 36 21 36 28A14 14 0 0 1 8 28C8 21 14 16 22 4ZM15 29A7 7 0 0 0 22 36" },
		{ nom: "Ground", titre: "Ground handling", classe: PageSol, i: "M4 40H40M10 40V5H34V40M28 21V26" },
		{ nom: "Service", titre: "Wear and maintenance", classe: PageEntretien, i: "M31 5A11 11 0 0 0 19 19L5 33A4 4 0 0 0 11 39L25 25A11 11 0 0 0 39 13L32 20L25 18L24 12Z" },
		{ nom: "Vibration", titre: "Vibration and control forces", classe: PageVibrations, i: "M2 22H9L14 8L20 36L26 12L31 28L34 22H42" },
		{ nom: "Performance", titre: "Performance tables", classe: PagePerfs, i: "M4 40H40M6 31L36 11M25 11H36V22" },
		{ nom: "Settings", titre: "Settings", classe: PageReglages, i: "M5 11H12M20 11H39M5 22H24M32 22H39M5 33H10M18 33H39M12 11a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M24 22a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M10 33a4 4 0 1 0 8 0a4 4 0 1 0 -8 0" }
	];

	class Tbm960Tablette extends BaseInstrument {
		constructor() {
			super();
			this.taille = "";
			this.defauts = {};
			this.n = 0;
			this.dernier = 0;
			this.alarmes = [];
			this.pages = [];
			this.page = 0;
			this.travail = 0;
			this.relie = false;
			/* gardes quand les pages sont refaites */
			this.vol = new Vol();
			this.charge = new Charge();
			this.differes = [];
		}
		get templateID() { return "TBM960_TABLETTE"; }
		get isInteractive() { return true; }

		connectedCallback() {
			super.connectedCallback();
			const adresse = String(this.getAttribute("url") || this.getAttribute("Url") || window.location.search || ""), q = /[?&]page=([1-9])/i.exec(adresse);
			this.pageAdresse = q ? Number(q[1]) : 0;
			this.racine = this.querySelector("#Tablette");
			this.noir = this.querySelector("#Noir");
			toucher(this.noir, () => this.allumer(true));
			this.lecteur = new Lecteur();
			this.V = this.lecteur.v;
			this.perfs = new Fiches(this.V);
			this.demarrage = new Demarrage();
			this.vibrations = new Vibrations();
			this.racineVue = new Vu(this.racine, false);
		}

		/* la page est dessinee pour 1464 x 984 et mise a l'echelle pour toute autre taille */
		cadrer() {
			const c = this.getBoundingClientRect(), l = c.width > 50 ? c.width : window.innerWidth || LARGEUR, h = c.height > 50 ? c.height : window.innerHeight || HAUTEUR, t = Math.round(l) + "x" + Math.round(h);
			if (t === this.taille) { return; }
			this.taille = t;
			const k = Math.min(l / LARGEUR, h / HAUTEUR);
			this.racine.style.transform = Math.abs(k - 1) < 0.001 ? "none" : "scale(" + k + ")";
		}

		construire() {
			const r = this.racine;
			while (r.firstChild) { r.removeChild(r.firstChild); }
			this.pages = [];
			/* bandeau */
			const h = boite(r, "bandeau", 0, 0, LARGEUR, 72), logo = dessin(h, 22, 0, 40, 72);
			forme(logo, "path", "rougeSvg", { d: "M12 22H22L14 50H4Z" });
			forme(logo, "path", "rougeSvg", { d: "M28 22H38L30 50H20Z" });
			etiquette(h, "marque gras g", 70, 0, 190, 70, "Raystudio");
			this.titre = new Texte(h, "t30 gras g", 268, 0, 420, 70);
			this.heure = new Texte(h, "t28 gras c", 700, 0, 150, 70);
			/* onglets de la page Engine ; caches pendant un message, qui passe a la meme place */
			this.onglets = ONGLETS_MOTEUR.map((nom, i) => { const b = new Bouton(h, 518 + i * 86, 5, i ? 100 : 78, 60, "moteur-onglet-" + (i + 1), nom, () => { this.pages[PAGE.moteur - 1].p.choisir(i); this.majOnglets(); }, "", "t24"); return { b: b, vu: new Vu(b.e, false) }; });
			this.puce = new Bouton(h, 866, 5, 270, 60, "alarmes", "", () => this.ouvrir(1), "puceAlarme", "t24");
			this.loupe = new Bouton(h, 1146, 5, 146, 60, "zoom", "Zoom", () => this.agrandir());
			new Bouton(h, 1302, 5, 146, 60, "ranger", "Stow", () => this.ranger(), "ranger");
			/* menu */
			const m = boite(r, "menu", 0, 72, 196, 912);
			this.menu = PAGES.map((p, i) => {
				const e = boite(m, "entree", 0, i * 101, 196, 101), s = dessin(e, 76, 11, 44, 44);
				e.setAttribute("nom", "menu-" + (i + 1));
				forme(s, "path", "icone", { d: p.i });
				etiquette(e, "t24 c", 0, 59, 196, 32, p.nom);
				boite(e, "marqueur", 0, 0, 8, 101);
				toucher(e, () => this.ouvrir(i + 1));
				return new Etat(e);
			});
			this.zone = boite(r, "zone", 220, 96, 1220, 864);
			/* panneau de chargement, a la place de la page ; fait au premier usage */
			this.couche = boite(r, "couche", 220, 96, 1220, 864);
			this.coucheVue = new Vu(this.couche, false);
			this.panneau = null;
			this.panneauOuvert = false;
			/* message passager, a la place du titre et de l'heure : il ne cache aucun bouton ; puis question */
			this.message = boite(r, "message", 252, 6, 602, 60);
			this.messageTexte = new Texte(this.message, "t24 gras c messageTexte", 14, 0, 570, 28);
			this.messageEtat = new Etat(this.message);
			this.messageVu = new Vu(this.message, false);
			this.clavier = new Clavier(r);
			this.voile = boite(r, "voile", 196, 72, 1268, 912);
			this.voileVu = new Vu(this.voile, false);
			const q = boite(this.voile, "question", 184, 270, 900, 340);
			this.qTitre = new Texte(q, "t40 gras c", 20, 40, 856, 56);
			this.qDetail = new Texte(q, "t28 c multi", 60, 116, 776, 80);
			new Bouton(q, 40, 228, 396, 78, "question-annuler", "Cancel", () => this.repondre(false));
			new Bouton(q, 460, 228, 396, 78, "question-confirmer", "Confirm", () => this.repondre(true), "danger");
		}

		/* ---- navigation ---- */
		ouvrir(n) {
			n = borner(Math.round(n) || 1, 1, PAGES.length);
			ecranChange();
			/* un message de la page d'avant ne suit pas, sauf s'il vient d'etre dit avec ce changement de page */
			if (n !== this.page && this.messageDebut !== this.horloge) { this.messageFin = 0; this.messageVu.mettre(false); }
			this.voileVu.mettre(false);
			this.suite = null;
			this.clavier.fermer();
			this.panneauOuvert = false;
			this.coucheVue.mettre(false);
			if (n !== this.page) { this.page = n; ecrire(PRE + "TAB_PAGE", "number", n); }
			this.pages.forEach((p, i) => { if (p) { p.vu.mettre(i === n - 1); } });
			const P = PAGES[n - 1];
			this.lecteur.choisir(P.classe.cles);
			if (!this.pages[n - 1]) {
				const z = boite(this.zone, "page", 0, 0, 1220, 864);
				this.pages[n - 1] = { p: new P.classe(z, this), vu: new Vu(z, true) };
			}
			this.titre.mettre(P.titre);
			this.menu.forEach((e, i) => e.mettre(i === n - 1 ? "choisi" : ""));
			const p = this.pages[n - 1].p;
			if (p.demarrer) { p.demarrer(); }
			this.alarmes = alarmes(this.V);
			p.maj(this.V, 0);
			this.majOnglets();
		}
		majOnglets() { const oui = this.page === PAGE.moteur && !this.messageVu.v; this.onglets.forEach((o, i) => { o.vu.mettre(oui); o.b.etat.mettre(i === ongletMoteur ? "choisi" : ""); }); }

		/* reglages ouverts sur l'identifiant SimBrief */
		ouvrirTiers() { this.ouvrir(PAGE.reglages); this.pages[PAGE.reglages - 1].p.montrer(true); }

		/* ---- chargement : montrer, faire confirmer, ecrire, relire ---- */
		/* source : "plan" ou "avion" ; mode : CHARGE, CARBURANT ou TOUT */
		charger(source, mode) {
			const r = refusSol(this.V);
			if (r) { this.dire(r, "refus"); return; }
			if (source === "plan") { this.charge.depuisPlan(this.vol.plan, this.V, mode); } else { this.charge.depuisAvion(this.V, mode); }
			if (!this.panneau) { this.panneau = new PanneauCharge(this.couche, this); }
			ecranChange(CHANGE_LONG);
			this.pages[this.page - 1].vu.mettre(false);
			this.panneauOuvert = true;
			this.coucheVue.mettre(true);
			this.panneau.ouvrir();
		}
		fermerPanneau() { ecranChange(CHANGE_LONG); this.panneauOuvert = false; this.coucheVue.mettre(false); this.pages[this.page - 1].vu.mettre(true); this.pages[this.page - 1].p.maj(this.V, 0); }
		/* postes et gallons : valeurs a ecrire, ou null. fini(ecarts) une seconde apres, avec ce que le jeu a vraiment garde */
		ecrireCharge(postes, gallons, fini) {
			if (postes) { postes.forEach((w, i) => { ecrire("PAYLOAD STATION WEIGHT:" + (i + 1), "pounds", w); this.lecteur.poser("s" + (i + 1), w); }); }
			if (gallons) { gallons.forEach((g, i) => { ecrire("FUELSYSTEM TANK QUANTITY:" + (i + 1), "gallons", g); this.lecteur.poser(i ? "droite" : "gauche", Math.max(0, g - INUTILISABLE)); }); }
			this.plusTard(1000, () => { ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "gauche", "droite", "masse"].forEach(c => this.lecteur.relire(c)); fini(ecartsCharge(this.V, postes, gallons)); });
		}
		/* a l'heure de la tablette, qui s'arrete avec elle */
		plusTard(ms, f) { this.differes.push({ t: this.horloge + ms, f: f }); }

		/* ---- commandes de la tablette ---- */
		ecrireTab(nom, cle, valeur) { ecrire(PRE + nom, "number", valeur); this.lecteur.poser(cle, valeur); }
		ranger() { if (this.enGrand()) { this.agrandir(); } this.ecrireTab("TAB_VISIBLE", "visible", 0); }
		/* la vue rapprochee de la tablette est la septieme vue d'instrument de cameras.cfg : type 2, rang 6 */
		enGrand() { return Math.round(this.V.vueType) === 2 && Math.round(this.V.vueRang) === 6; }
		agrandir() {
			const grand = this.enGrand();
			if (!grand) { this.vueAvant = this.V.vueType > 0 ? [Math.round(this.V.vueType), Math.round(this.V.vueRang)] : [1, 1]; }
			const v = grand ? this.vueAvant || [1, 1] : [2, 6];
			ecrire("CAMERA VIEW TYPE AND INDEX:0", "number", v[0]);
			window.setTimeout(() => ecrire("CAMERA VIEW TYPE AND INDEX:1", "number", v[1]), 120);
		}
		allumer(oui) { ecranChange(CHANGE_LONG); this.ecrireTab("TAB_ALLUMEE", "allumee", oui ? 1 : 0); this.montrer(); }
		eclairer() {
			const x = this.V.lum >= 10 ? Math.min(this.V.lum, 100) : REGLAGES.luminosite, o = (0.12 + 0.88 * x / 100).toFixed(2);
			if (o !== this.opacite) { this.opacite = o; this.racine.style.opacity = o; }
		}
		unites(bit, oui) {
			const x = oui ? U.code | bit : U.code & ~bit;
			if (x === U.code) { return; }
			this.ecrireTab("TAB_UNITES", "unites", x);
			this.changerUnites(x);
		}
		changerUnites(x) { U.code = x; const n = this.page; this.construire(); this.page = n; this.ouvrir(n); }

		/* ---- commandes autour de l'avion ---- */
		/* vrai si l'ordre en cours est "ouvert" ou "pose" */
		ouvert(g) { return g.but ? g.but(this.V) : g.pos(this.V) > 0.5; }
		commander(cle) {
			const g = AU_SOL[cle], oui = !this.ouvert(g), r = g.refus(this.V, oui);
			if (r) { this.dire(r, "refus"); return; }
			this.agir(cle, oui);
		}
		agir(cle, oui) {
			const g = AU_SOL[cle];
			g.agir(oui);
			g.ordre(oui, this.lecteur);
			this.pages[this.page - 1].p.maj(this.V, 0);
		}

		/* ---- entretien ---- */
		/* "" si un travail peut commencer */
		refusTravail() { const V = this.V; return this.travail ? "A job is already in progress." : refusSol(V) || (V.feu > 0.5 ? "Engine running: shut it down first." : demarreur(V) ? "Starter engaged: wait for it to stop." : ""); }
		demander(n) {
			const r = this.refusTravail();
			if (r) { this.dire(r, "refus"); return; }
			ecrire(PRE + "ENTRETIEN_ORDRE", "number", n);
			this.travail = n;
			this.travailFin = this.horloge + REGLAGES.reponseDuree;
			this.dire("Work requested...", "attente");
		}
		suivreTravail() {
			const x = Math.round(this.V.reponse);
			if (x === 0) { this.reponseLue = 0; }
			else if (x !== this.reponseLue) {
				this.reponseLue = x;
				if (x === -1) { this.dire("Refused: airplane in flight or moving.", "refus"); }
				else if (x === -2) { this.dire("Refused: engine running.", "refus"); }
				else { this.dire(TRAVAUX[x] ? TRAVAUX[x] + "." : "Job " + x + " done.", "bon"); }
				this.travail = 0;
				ecrire(PRE + "ENTRETIEN_REPONSE", "number", 0);
				this.lecteur.lire(true);
			}
			if (this.travail && this.horloge > this.travailFin) {
				this.travail = 0;
				ecrire(PRE + "ENTRETIEN_ORDRE", "number", 0);
				this.dire("Airplane systems not responding: job canceled.", "refus");
			}
		}

		/* ---- messages ---- */
		dire(texte, sorte) {
			/* trop long pour une ligne : coupe apres les deux-points */
			this.messageTexte.mettre(texte.length > 44 ? texte.replace(": ", ":\n") : texte);
			this.messageEtat.mettre(sorte);
			this.messageVu.mettre(true);
			this.majOnglets();
			this.messageDebut = this.horloge;
			this.messageFin = this.horloge + REGLAGES.messageDuree;
		}
		confirmer(titre, detail, suite) { this.qTitre.mettre(titre); this.qDetail.mettre(detail); this.suite = suite; ecranChange(CHANGE_LONG); this.voileVu.mettre(true); }
		repondre(oui) { const f = this.suite; this.suite = null; ecranChange(CHANGE_LONG); this.voileVu.mettre(false); if (oui && f) { f(); } }

		/* ---- marche ---- */
		montrer() {
			const range = this.V.visible < 0.5 && this.V.position < 0.5, oui = this.V.allumee > 0.5 && !range;
			this.affiche = oui;
			this.racineVue.mettre(oui);
			this.noir.style.display = oui ? "none" : "block";
		}
		Init() { super.Init(); }
		Update() {
			super.Update();
			try {
				this.actualiser();
				this.mouvement();
			} catch (e) {
				/* une panne ne doit ni figer les autres ecrans ni remplir le journal */
				const m = String(e);
				if (!this.defauts[m]) { this.defauts[m] = true; console.error("TBM960_Tablette: " + m + "\n" + (e.stack || "")); }
			}
		}
		/* schema anime : seulement tablette allumee et sortie, page Engine, onglet Live, sans question ni panneau par-dessus */
		mouvement() { if (this.affiche && this.page === PAGE.moteur && ongletMoteur === 0 && !this.panneauOuvert && !this.voileVu.v) { this.pages[PAGE.moteur - 1].p.animer(montre()); } }
		actualiser() {
			const t = window.performance && performance.now ? performance.now() : Date.now();
			if (this.pret2 && t - this.dernier < REGLAGES.cadence - 4) { return; }
			this.dernier = t;
			this.horloge = t;
			if (!this.pret2) {
				this.pret2 = true;
				this.lecteur.choisir(["page"]);
				U.code = borner(Math.round(this.V.unites), 0, 7);
				this.construire();
				this.ouvrir(this.pageAdresse || Math.round(this.V.page) || 1);
				this.montrer();
				this.eclairer();
			}
			const n = this.n++, V = this.V;
			if (n % 10 === 0) { this.cadrer(); }
			this.lecteur.lire(false);
			this.demarrage.maj(V);
			this.vibrations.maj(V);
			this.suivreTravail();
			if (this.differes.length) { const prets = this.differes.filter(d => t >= d.t); this.differes = this.differes.filter(d => t < d.t); prets.forEach(d => d.f()); }
			if (n % 10 === 0) { this.vol.restaurer(); }
			/* deux secondes apres l'ouverture, tablette allumee ou non : le jeu met deux secondes a se brancher, elles ne seront plus prises sur la premiere recherche de terrain */
			if (n === 20) { Terrains.preparer(); }
			if (this.vol.plan !== this.planVu) { this.planVu = this.vol.plan; this.perfs.planChange(this.planVu); }
			if (n % 2 === 0) { this.montrer(); }
			if (!this.affiche) { return; }
			if (n % 3 === 0) { const g = this.enGrand(); this.loupe.mettre(g ? "Back" : "Zoom", g ? "choisi" : ""); }
			if (n % 5 === 0) {
				this.eclairer();
				/* une valeur hors de 0 a 7 est d'abord ramenee dans la plage, sinon elle ne serait jamais egale et l'ecran serait refait deux fois par seconde */
				const u = borner(Math.round(V.unites), 0, 7);
				if (u !== U.code) { this.changerUnites(u); }
				this.alarmes = alarmes(V);
				this.relie = V.fadec > 0.5 || V.itt !== 0 || V.ng > 0.1;
				const L = this.alarmes, grave = L.length ? L[0].n : 0, nb = L.filter(a => a.n >= 2).length;
				/* un message blanc n'est pas une alerte, mais "No alerts" en vert ferait croire qu'il n'y a rien a lire */
				this.puce.mettre(nb ? (nb > 1 ? nb + " alerts" : L[0].t) : !this.relie ? "No system data" : L.length > 1 ? L.length + " messages" : L.length ? L[0].t : "No alerts", nb ? String(grave) : !this.relie ? "2" : L.length ? "1" : "0");
				const s = Math.floor(V.zulu / 60);
				this.heure.mettre(V.zulu > 0 ? deux(Math.floor(s / 60) % 24) + ":" + deux(s % 60) + "Z" : "");
			}
			if (this.messageFin && t > this.messageFin) { this.messageFin = 0; this.messageVu.mettre(false); this.majOnglets(); }
			if (this.panneauOuvert) { this.panneau.maj(V, n); } else { this.pages[this.page - 1].p.maj(V, n); }
		}
	}

	/* acces aux calculs pour la page d'essai */
	Tbm960Tablette.outils = {
		PRE: PRE, LECTURES: LECTURES, COMMUN: COMMUN, PAGES: PAGES, AU_SOL: AU_SOL, TRAVAUX: TRAVAUX, POSTES: POSTES, MANUEL: MANUEL, U: U, performances: performances, chargement: chargement, limites: limites, alarmes: alarmes, interpoler: interpoler,
		PAGE: PAGE, PISTES: PISTES, SAISIES: SAISIES, CHAMPS: CHAMPS, SimBrief: SimBrief, Terrains: Terrains, Vol: Vol, Charge: Charge, Fiches: Fiches, Memoire: Memoire, reduirePlan: reduirePlan, relirePlan: relirePlan, trierPlan: trierPlan,
		autreAvion: autreAvion, agePlan: agePlan, masquer: masquer, ecartsCharge: ecartsCharge, utilisable: utilisable, lireMetar: lireMetar, ventPiste: ventPiste, altitudePression: altitudePression, calculPiste: calculPiste, cran: cran, couper: couper,
		ecartsLimites: ecartsLimites, masseHaut: masseHaut, heures: heures, autonomie: autonomie, TABLE_VR: TABLE_VR, PIECES: PIECES, etatMoteur: etatMoteur, chargeBatterie: chargeBatterie, calagePales: calagePales, aideImport: aideImport, troncons: troncons
	};

	registerInstrument("tbm960-tablette", Tbm960Tablette);
})();

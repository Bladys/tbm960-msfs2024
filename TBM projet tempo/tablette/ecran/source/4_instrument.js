	/* ============================== 11. Instrument ============================== */

	const PAGES = [
		{ nom: "Accueil", titre: "\u00c9tat de l'avion", classe: PageAccueil, i: "M22 3L26 14L42 23V27L26 23L25 35L31 39V42L22 40L13 42V39L19 35L18 23L2 27V23L18 14Z" },
		{ nom: "Moteur", titre: "Moteur et FADEC", classe: PageMoteur, i: "M7 34A18 18 0 1 1 37 34M22 25L32 13M20 25a2 2 0 1 0 4 0a2 2 0 1 0 -4 0" },
		{ nom: "Masse", titre: "Carburant et masse", classe: PageMasse, i: "M22 4C30 16 36 21 36 28A14 14 0 0 1 8 28C8 21 14 16 22 4ZM15 29A7 7 0 0 0 22 36" },
		{ nom: "Au sol", titre: "Autour de l'avion, au sol", classe: PageSol, i: "M4 40H40M10 40V5H34V40M28 21V26" },
		{ nom: "Entretien", titre: "Usure et entretien", classe: PageEntretien, i: "M31 5A11 11 0 0 0 19 19L5 33A4 4 0 0 0 11 39L25 25A11 11 0 0 0 39 13L32 20L25 18L24 12Z" },
		{ nom: "Vibrations", titre: "Vibrations et efforts", classe: PageVibrations, i: "M2 22H9L14 8L20 36L26 12L31 28L34 22H42" },
		{ nom: "Perfs", titre: "Performances du manuel", classe: PagePerfs, i: "M4 40H40M6 31L36 11M25 11H36V22" },
		{ nom: "R\u00e9glages", titre: "R\u00e9glages", classe: PageReglages, i: "M5 11H12M20 11H39M5 22H24M32 22H39M5 33H10M18 33H39M12 11a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M24 22a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M10 33a4 4 0 1 0 8 0a4 4 0 1 0 -8 0" }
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
		}
		get templateID() { return "TBM960_TABLETTE"; }
		get isInteractive() { return true; }

		connectedCallback() {
			super.connectedCallback();
			const adresse = String(this.getAttribute("url") || this.getAttribute("Url") || window.location.search || ""), q = /[?&]page=([1-8])/i.exec(adresse);
			this.pageAdresse = q ? Number(q[1]) : 0;
			this.racine = this.querySelector("#Tablette");
			this.noir = this.querySelector("#Noir");
			toucher(this.noir, () => this.allumer(true));
			this.lecteur = new Lecteur();
			this.V = this.lecteur.v;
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
			this.puce = new Bouton(h, 866, 8, 352, 56, "alarmes", "", () => this.ouvrir(1), "puceAlarme");
			new Bouton(h, 1234, 8, 214, 56, "ranger", "Ranger", () => this.ranger(), "ranger");
			/* menu */
			const m = boite(r, "menu", 0, 72, 196, 912);
			this.menu = PAGES.map((p, i) => {
				const e = boite(m, "entree", 0, i * 114, 196, 114), s = dessin(e, 76, 18, 44, 44);
				e.setAttribute("nom", "menu-" + (i + 1));
				forme(s, "path", "icone", { d: p.i });
				etiquette(e, "t24 c", 0, 68, 196, 32, p.nom);
				boite(e, "marqueur", 0, 0, 8, 114);
				toucher(e, () => this.ouvrir(i + 1));
				return new Etat(e);
			});
			this.zone = boite(r, "zone", 220, 96, 1220, 864);
			/* message passager, a la place du titre et de l'heure : il ne cache aucun bouton ; puis question */
			this.message = boite(r, "message", 252, 6, 602, 60);
			this.messageTexte = new Texte(this.message, "t24 gras c messageTexte", 14, 0, 570, 28);
			this.messageEtat = new Etat(this.message);
			this.messageVu = new Vu(this.message, false);
			this.voile = boite(r, "voile", 196, 72, 1268, 912);
			this.voileVu = new Vu(this.voile, false);
			const q = boite(this.voile, "question", 184, 270, 900, 340);
			this.qTitre = new Texte(q, "t40 gras c", 20, 40, 856, 56);
			this.qDetail = new Texte(q, "t28 c multi", 60, 116, 776, 80);
			new Bouton(q, 40, 228, 396, 78, "question-annuler", "Annuler", () => this.repondre(false));
			new Bouton(q, 460, 228, 396, 78, "question-confirmer", "Confirmer", () => this.repondre(true), "danger");
		}

		/* ---- navigation ---- */
		ouvrir(n) {
			n = borner(Math.round(n) || 1, 1, PAGES.length);
			this.voileVu.mettre(false);
			this.suite = null;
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
		}

		/* ---- commandes de la tablette ---- */
		ecrireTab(nom, cle, valeur) { ecrire(PRE + nom, "number", valeur); this.lecteur.poser(cle, valeur); }
		ranger() { this.ecrireTab("TAB_VISIBLE", "visible", 0); }
		allumer(oui) { this.ecrireTab("TAB_ALLUMEE", "allumee", oui ? 1 : 0); this.montrer(); }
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
		demander(n) {
			const V = this.V, r = refusSol(V) || (V.feu > 0.5 ? "Moteur en marche : coupez-le d'abord." : demarreur(V) ? "Le d\u00e9marreur tourne : attendez son arr\u00eat." : "");
			if (this.travail) { this.dire("Un travail est d\u00e9j\u00e0 en cours.", "refus"); return; }
			if (r) { this.dire(r, "refus"); return; }
			ecrire(PRE + "ENTRETIEN_ORDRE", "number", n);
			this.travail = n;
			this.travailFin = this.horloge + REGLAGES.reponseDuree;
			this.dire("Travail demand\u00e9...", "attente");
		}
		suivreTravail() {
			const x = Math.round(this.V.reponse);
			if (x === 0) { this.reponseLue = 0; }
			else if (x !== this.reponseLue) {
				this.reponseLue = x;
				if (x === -1) { this.dire("Refus\u00e9 : avion en vol ou en mouvement.", "refus"); }
				else if (x === -2) { this.dire("Refus\u00e9 : moteur en marche.", "refus"); }
				else { this.dire(TRAVAUX[x] ? TRAVAUX[x] + "." : "Travail " + x + " termin\u00e9.", "bon"); }
				this.travail = 0;
				ecrire(PRE + "ENTRETIEN_REPONSE", "number", 0);
				this.lecteur.lire(true);
			}
			if (this.travail && this.horloge > this.travailFin) {
				this.travail = 0;
				ecrire(PRE + "ENTRETIEN_ORDRE", "number", 0);
				this.dire("Les syst\u00e8mes de l'avion ne r\u00e9pondent pas : travail annul\u00e9.", "refus");
			}
		}

		/* ---- messages ---- */
		dire(texte, sorte) {
			/* trop long pour une ligne : coupe apres les deux-points */
			this.messageTexte.mettre(texte.length > 44 ? texte.replace(" : ", " :\n") : texte);
			this.messageEtat.mettre(sorte);
			this.messageVu.mettre(true);
			this.messageFin = this.horloge + REGLAGES.messageDuree;
		}
		confirmer(titre, detail, suite) { this.qTitre.mettre(titre); this.qDetail.mettre(detail); this.suite = suite; this.voileVu.mettre(true); }
		repondre(oui) { const f = this.suite; this.suite = null; this.voileVu.mettre(false); if (oui && f) { f(); } }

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
			} catch (e) {
				/* une panne ne doit ni figer les autres ecrans ni remplir le journal */
				const m = String(e);
				if (!this.defauts[m]) { this.defauts[m] = true; console.error("TBM960_Tablette : " + m + "\n" + (e.stack || "")); }
			}
		}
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
			if (n % 2 === 0) { this.montrer(); }
			if (!this.affiche) { return; }
			if (n % 5 === 0) {
				this.eclairer();
				if (Math.round(V.unites) !== U.code) { this.changerUnites(borner(Math.round(V.unites), 0, 7)); }
				this.alarmes = alarmes(V);
				this.relie = V.fadec > 0.5 || V.itt !== 0 || V.ng > 0.1;
				const L = this.alarmes, grave = L.length ? L[0].n : 0, nb = L.filter(a => a.n >= 2).length;
				this.puce.mettre(nb ? (nb > 1 ? nb + " alarmes" : L[0].t) : this.relie ? "Aucune alarme" : "Syst\u00e8mes sans donn\u00e9es", nb ? String(grave) : this.relie ? "0" : "2");
				const s = Math.floor(V.zulu / 60);
				this.heure.mettre(V.zulu > 0 ? deux(Math.floor(s / 60) % 24) + ":" + deux(s % 60) + " Z" : "");
			}
			if (this.messageFin && t > this.messageFin) { this.messageFin = 0; this.messageVu.mettre(false); }
			this.pages[this.page - 1].p.maj(V, n);
		}
	}

	/* acces aux calculs pour la page d'essai */
	Tbm960Tablette.outils = {
		PRE: PRE, LECTURES: LECTURES, COMMUN: COMMUN, PAGES: PAGES, AU_SOL: AU_SOL, TRAVAUX: TRAVAUX, POSTES: POSTES, MANUEL: MANUEL, U: U, performances: performances, chargement: chargement, limites: limites, alarmes: alarmes, interpoler: interpoler
	};

	registerInstrument("tbm960-tablette", Tbm960Tablette);
})();

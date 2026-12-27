/* 55_automanette.js : automanette du TBM 960 (manuel p766 a p775). La logique (G.Automanette) ne connait pas le jeu : elle recoit un etat e et rend une position de
   manette. G.AutomanetteJeu la relie au simulateur et aux ecrans pilotes. Le jeu ne porte pas cette fonction : autothrottle_available reste a 0 dans systems.cfg.
   Regle premiere : la main du pilote l'emporte toujours. Les ordres de la vraie manette du joueur ne sont jamais bloques. [E] : valeur a nous, absente du manuel. */
G.VERT = { AUCUN: 0, PIT: 1, VS: 2, FLC: 3, ALT: 4, PATH: 5, GP: 6, GS: 7, CAP: 8, TO: 9, GA: 10, FPA: 11, FLARE: 12, LVL: 13 };   /* numeros du kit de la base */
/* couple d'un programme du manuel, en %, a l'altitude-pression et a l'ecart de temperature donnes */
G.coupleProgramme = function (nom, alt, ecart) {
	const T = G.COUPLES, place = (L, x) => { x = G.borner(x, L[0], L[L.length - 1]); let i = 0; while (i < L.length - 2 && x > L[i + 1]) { i++; } return [i, (x - L[i]) / (L[i + 1] - L[i])]; };
	const [i, u] = place(T.alt, alt), [j, v] = place(T.ecart, ecart), t = T[nom], h = k => t[k][j] + (t[k][j + 1] - t[k][j]) * v; return h(i) + (h(i + 1) - h(i)) * u;
};
/* montee maximale : tables a 124 kt et a 170 kt (M 0,40) ; entre les deux, a proportion */
G.coupleMontee = function (alt, ecart, ias, sep) { const s = sep ? "_S" : "", a = G.coupleProgramme("MXCL124" + s, alt, ecart), b = G.coupleProgramme("MXCL170" + s, alt, ecart); return a + (b - a) * G.borner((ias - 124) / 46, 0, 1); };
/* plages de vitesse selon volets et train. Hautes : VFE 178 et 122, VLE 178, VMO 266 [p38]. Basses : un dixieme au-dessus des decrochages lus sur la bande de vitesse,
   81 lisse et 65 tout sorti [p68] ; volets TO : entre les deux [E] */
G.plageVitesse = function (volets, train) { return { bas: volets > 20 ? 72 : volets > 5 ? 80 : 89, haut: Math.min(266, train > 0.05 ? 178 : 266, volets > 11 ? 122 : volets > 1 ? 178 : 266) }; };

/* mode FMS : vitesse visee ; en croisiere par programme la base n'en donne pas, sauf la contrainte du trajet en cours [p770] */
G.vitesseFms = e => (e.fmsIas > 0 ? e.fmsIas : e.fmsSource === "Constraint" && !e.fmsMaxMach && e.fmsMax > 0 ? e.fmsMax : 0);

G.Automanette = class {
	constructor() {
		this.etat = "Off"; this.mode = ""; this.arme = ""; this.ias = null; this.mach = null;      /* ce que montre l'ecran pilote */
		this.voix = 0; this.flash = 0; this.attend = false;                                        /* voix : 1 une fois, 2 jusqu'a l'acquittement */
		this.levier = null; this.cible = 0; this.vert = -1; this.sens = 1; this.depuis = 0; this.latchTO = false; this.bloque = false; this.iasTenue = null;
		this.acc = 0; this.iasF = null; this.trqF = null; this.dTrq = 0; this.vzF = null; this.dVz = 0; this.itt = 0; this.surv = 0; this.sous = 0; this.tItt = 0; this.tAir = 0; this.tSol = 0; this.raison = ""; this.refus = 0; this.faute = ""; this.tDeb = 0;
	}
	get active() { return this.etat === "On"; }
	/* touche AT du panneau. Au sol : arme TO ; en vol : engage ; une seconde fois : debraye normalement */
	touche(e) {
		if (this.etat === "On" && this.mode !== "PROT") { if (this.faute) { this.bloque = true; } return this.debraye(false, "touche AT"); }
		if (this.etat === "Armed") { this.etat = "Off"; this.arme = ""; return; }
		/* en mode FMS, plus d'engagement une fois la descente capturee [p773] */
		this.refus = !e.courant ? 1 : e.trims === false ? 3 : !e.servo ? 2 : !e.moteur ? 4 : e.levier < -0.002 ? 5 : !e.sol && !e.manuel && (e.vert === G.VERT.GS || e.vert === G.VERT.GP) ? 6 : 0; if (this.refus) { return; }
		this.attend = false; this.voix = 0; this.flash = 0;
		if (e.sol) { this.etat = "Armed"; this.arme = "TO"; this.mode = ""; } else { this.engage(e); }
	}
	/* AT DISC sur la manette, AP/TRIM DISC au volant : debraye, ou acquitte l'annonce qui clignote */
	coupe() {
		if (this.etat === "On") { if (this.mode === "PROT" || this.faute) { this.bloque = true; } return this.debraye(false, "AT DISC"); }
		if (this.etat === "Armed") { this.etat = "Off"; this.arme = ""; return; }
		if (this.etat === "Disconnected") { this.etat = "Off"; this.attend = false; this.flash = 0; this.voix = 0; }
	}
	/* la main force la manette : debrayage non normal [p768] */
	/* une cause de protection deja la : le geste du pilote l'emporte, elle attend que la vitesse soit revenue */
	force() { if (this.etat === "On") { if (this.mode === "PROT" || this.faute) { this.bloque = true; } this.debraye(true, "manette forcee a la main"); } }
	engage(e) { this.etat = "On"; this.mode = ""; this.arme = ""; this.attend = false; this.latchTO = false; this.levier = G.borner(e.levier, 0, 1); this.cible = Math.max(0, e.couple); this.vert = -1; this.depuis = 0; this.itt = this.surv = this.sous = 0; this.iasTenue = null; this.raison = ""; }
	debraye(anormal, raison) { this.etat = "Disconnected"; this.mode = ""; this.arme = ""; this.ias = this.mach = null; this.latchTO = false; this.levier = null; this.attend = anormal; this.flash = 5; this.voix = anormal ? 2 : 1; this.raison = raison; this.tDeb = 0; }
	/* mode de l'automanette d'apres le mode vertical du directeur de vol et la source de vitesse [p774 et p775] */
	choisit(e) {
		const V = G.VERT, v = e.vert, neuf = v !== this.vert; this.vert = v;
		if (v === V.TO || v === V.GA) { this.latchTO = true; }
		/* TO garde la main jusqu'a 400 ft et tant qu'aucun autre mode n'est choisi ; sans directeur de vol, jusqu'a 1 000 ft [E, hauteurs du manuel p766 et p774] */
		if (this.latchTO && v !== V.TO && v !== V.GA && !e.sol && e.agl > (v === V.AUCUN ? 1000 : 400)) { this.latchTO = false; }
		if (this.latchTO) { return "TO"; }
		if (v === V.FLC) { const d = e.altVoulue - e.altInd; if (neuf || Math.abs(d) > 150) { this.sens = d >= 0 ? 1 : -1; } return this.sens > 0 ? "CLIMB" : "DESC"; }
		if (!e.manuel && (v === V.ALT || v === V.CAP || v === V.LVL) && !(G.vitesseFms(e) > 0)) { return e.sep ? "MXCR" : /^(RCR|MXCR|LRCR)$/.test(e.fmsProg) ? e.fmsProg : "RCR"; }
		return "SPD";
	}
	maj(e) {
		const dt = e.dt; if (!(dt > 0)) { return null; }
		/* vitesse et couple lisses, avec leur pente */
		if (this.iasF === null) { this.iasF = e.ias; this.trqF = e.couple; }
		const a0 = this.iasF, k = 1 - Math.exp(-dt / 0.5); this.iasF += (e.ias - this.iasF) * k; this.acc += ((this.iasF - a0) / dt - this.acc) * (1 - Math.exp(-dt / 1.1));
		const t0 = this.trqF; this.trqF += (e.couple - this.trqF) * (1 - Math.exp(-dt / 0.25)); this.dTrq += ((this.trqF - t0) / dt - this.dTrq) * (1 - Math.exp(-dt / 0.3));
		if (this.vzF === null) { this.vzF = e.vz; } const z0 = this.vzF; this.vzF += (e.vz - this.vzF) * (1 - Math.exp(-dt / 1.2)); this.dVz = this.vzF - z0;
		this.tAir = e.sol ? 0 : this.tAir + dt; this.tSol = e.sol ? this.tSol + dt : 0;
		if (this.etat === "Disconnected") { this.tDeb += dt; this.flash = Math.max(0, this.flash - dt); if (!this.attend && this.flash <= 0) { this.etat = "Off"; this.voix = 0; } }

		const P = G.plageVitesse(e.volets, e.train), ok = e.courant && e.servo && e.moteur;
		/* protections : moins de puissance en survitesse ou au-dela de 840 degres, plus en sous-vitesse. Coupees sous 400 ft, au sol, moteur en depart, ESP coupe [p766 a p768] */
		this.tItt = e.itt > 843 ? this.tItt + dt : 0;
		const pret = ok && !e.sol && e.agl >= 400 && !e.espOff && this.tAir > 5, faute = !pret ? "" : e.ias > P.haut + 3 ? "haut" : e.ias > 30 && e.ias < P.bas ? "bas" : this.tItt > 3 ? "itt" : "";
		this.faute = faute;
		if (!faute && this.bloque && e.ias < P.haut - 2 && e.ias > P.bas + 5) { this.bloque = false; }
		if (this.etat === "On" && this.mode === "PROT") {
			const fini = !pret || (this.prot === "haut" ? e.ias < P.haut - 3 : this.prot === "bas" ? e.ias > P.bas + 8 : e.itt < 835 && this.itt <= 0.05);
			if (fini) { this.etat = "Off"; this.mode = ""; this.levier = null; return this.rend(null); }
		} else if ((this.etat === "Off" || this.etat === "Disconnected") && faute && !this.bloque && e.levier >= -0.002) { this.engage(e); this.mode = "PROT"; this.prot = faute; this.voix = 0; this.flash = 0; }

		if (this.etat === "Armed") {
			if (!ok) { this.etat = "Off"; this.arme = ""; }
			else if (e.couple >= 75 && e.levier > 0) { this.engage(e); this.latchTO = true; }                           /* « more than around 75% » [p768] */
			else if (this.tAir > 5) { this.etat = "Off"; this.arme = ""; }                              /* deja en vol sans la puissance : l'armement tombe [E] */
		}
		if (this.etat !== "On") { return this.rend(null); }
		if (!ok) { this.debraye(true, !e.moteur ? "moteur arrete" : "servomoteur sans courant"); return this.rend(null); }
		this.depuis += dt;
		if (this.tAir > 5 && e.ias < 30) { this.debraye(true, "vitesse indiquee absente"); return this.rend(null); }                                                                  /* anemometre en panne [E] */
		if (this.mode !== "PROT") {
			const m = this.choisit(e);
			if (!e.manuel && (this.vert === G.VERT.GS || this.vert === G.VERT.GP) && this.mode !== "") { this.debraye(true, "capture de la descente en mode FMS"); return this.rend(null); }  /* [p768] */
			if (this.tSol > 1 && m !== "TO") { this.debraye(false, "roues au sol"); return this.rend(null); }                                                                  /* [E] */
			if (m !== this.mode) { this.mode = m; this.iasTenue = null; }
		}
		/* vitesse visee : molette (MAN) ou plan de vol (FMS) */
		let v = null; this.ias = this.mach = null;
		if (this.mode === "SPD") {
			const enMach = e.manuel ? e.selEnMach : e.fmsEnMach && e.fmsMach > 0, M = e.manuel ? e.selMach : e.fmsMach, I = e.manuel ? e.selIas : G.vitesseFms(e);
			if (enMach && M > 0.05) { this.mach = M; v = e.mach > 0.05 ? M * e.ias / e.mach : e.ias; }
			else if (I > 0) { this.ias = Math.round(I); v = I; }
			else { if (this.iasTenue === null) { this.iasTenue = Math.round(e.ias); } v = this.ias = this.iasTenue; }           /* plan de vol sans vitesse : celle du moment [E] */
			v = G.borner(v, P.bas, P.haut);
		} else if (this.mode === "PROT") { v = this.prot === "haut" ? P.haut - 5 : this.prot === "bas" ? P.bas + 10 : null; }

		/* couple permis : le disponible, 100 % au plus ; ITT ramenee sous 840 degres */
		this.itt = G.borner(this.itt + (e.itt > 838 ? 2.5 * G.borner((e.itt - 838) / 8, 0, 1) : -0.5) * dt, 0, 45);
		const max = Math.max(5, Math.min(100, e.dispo) - this.itt); let c;
		if (v !== null) {
			/* l'ecart de vitesse demande une acceleration douce, l'acceleration regle le couple. Une montee ou une descente qui commence est anticipee :
			   1 000 ft/min de plus demandent environ 30 % de couple a 3 200 kg (poids x vitesse de montee / puissance utile) ; on en donne les deux tiers */
			const av = G.borner(0.1 * (v - this.iasF), -1.3, 1.1); this.cible += G.borner(6 * (av - this.acc), -9, 9) * dt + 0.021 * this.dVz; this.cible = G.borner(this.cible, Math.max(0, e.couple - 18), Math.min(max, e.couple + 18)); c = this.cible;
			this.surv = this.sous = 0;
		} else {
			const d = e.ecartIsa, s = e.sep ? "_S" : "";
			c = this.mode === "TO" || this.mode === "PROT" ? max : this.mode === "CLIMB" ? G.coupleMontee(e.altPression, d, e.ias, e.sep) : this.mode === "DESC" ? 18 * G.borner(e.altPression / 31000, 0, 1) : G.coupleProgramme(this.mode + (this.mode === "MXCR" ? s : ""), e.altPression, d);
			if (this.mode === "PROT") { c = Math.min(max, this.cible); }
			/* garde-fou de vitesse dans les modes a couple fixe ; en croisiere FMS, aussi les limites du plan de vol (250 kt sous 10 000 ft, aerodrome) */
			const haut = !e.manuel && !e.fmsMaxMach && e.fmsMax > P.bas + 5 && /CR$/.test(this.mode) ? Math.min(P.haut, e.fmsMax) : P.haut;
			this.surv = G.borner(this.surv + (this.iasF + 2 * this.acc > haut ? 0.8 * (this.iasF + 2 * this.acc - haut) : -4) * dt, 0, 100);
			this.sous = e.agl > 400 && !e.sol ? G.borner(this.sous + (this.iasF < P.bas ? 1.5 * (P.bas - this.iasF) : -4) * dt, 0, 100) : 0;
			c = G.borner(c - this.surv + this.sous, 0, max); const vif = this.mode === "TO" ? 25 : 9; this.cible += G.borner(c - this.cible, -vif * dt, vif * dt); this.cible = Math.min(this.cible, max); c = this.cible;
		}
		/* servomoteur : vitesse proportionnelle a l'ecart de couple, 12 % de course par seconde au plus, 25 en TO [E] ; le couple est lu une seconde en avance, le moteur traine */
		const ec = c - (this.trqF + 1.2 * this.dTrq); this.levier = G.borner(this.levier + (Math.abs(ec) < 0.35 ? 0 : G.borner(0.5 * ec, this.mode === "TO" ? -25 : -12, this.mode === "TO" ? 25 : 12)) * dt / 100, 0, 1);
		return this.rend(this.levier);
	}
	rend(l) { if (this.etat !== "On") { this.ias = this.mach = null; } return l; }
};

/* lien avec le jeu : lit l'etat, pousse la manette, ecoute les touches et la main du joueur, renseigne les ecrans pilotes */
G.AutomanetteJeu = class {
	constructor(sdk, common, bus) {
		this.at = new G.Automanette(); this.bus = bus; this.pub = bus.getPublisher(); this.t = null; this.v = {}; this.envoye = null; this.tPose = 0; this.faux = 0; this.main = { ref: null, der: null, touches: 0 }; this.dit = {}; this.e = null; this.cles = null; this.tBruit = 0; this.colle = false; this.saut = this.nSaut = 0; this.tCoupe = 0; this.offVu = false; this.rappel = null; this.parti = 0; this.tParti = 0; this.tOff = 0; this.tGa = 0; this.recues = 0;
		this.f = { fmsIas: -1, fmsMach: -1, fmsEnMach: false, fmsProg: "", vert: 0, fmsMax: -1, fmsMaxMach: false, fmsSource: "" }; const s = bus.getSubscriber(), ecoute = (n, f) => s.on(n).handle(G.sur("automanette, " + n, f));
		ecoute("fma_data", d => { if (d) { const v = d.verticalActive || 0; if (v !== this.f.vert && (v === G.VERT.TO || v === G.VERT.GA)) { this.tGa = 1; this.tOff = 0; } this.f.vert = v; } });
		ecoute("fms_speed_active_target_ias", x => { this.f.fmsIas = x; }); ecoute("fms_speed_active_target_mach", x => { this.f.fmsMach = x; }); ecoute("fms_speed_active_target_is_mach", x => { this.f.fmsEnMach = !!x; }); ecoute("fms_speed_computed_schedule", x => { this.f.fmsProg = String(x || "").trim().toUpperCase(); });
		ecoute("fms_speed_computed_max_ias", x => { this.f.fmsMax = x; }); ecoute("fms_speed_computed_max_is_mach", x => { this.f.fmsMaxMach = !!x; }); ecoute("fms_speed_computed_max_source", x => { this.f.fmsSource = String(x || ""); });
		/* voix « Autothrottle », par le service des sons de la base */
		G.sur("automanette, voix", () => { new sdk.AuralAlertRegistrationManager(bus).register({ uuid: "tbm960-automanette", queue: "g3000-aural-primary", priority: -90, sequence: "aural_autothrottle_f", continuous: false, repeat: false }); })();
		sdk.KeyEventManager.getManager(bus).then(G.sur("automanette, touches", k => {
			this.cles = k; const A = ["AUTO_THROTTLE_ARM", "AUTOTHROTTLE_ARM"], D = ["AUTO_THROTTLE_DISCONNECT", "AUTOTHROTTLE_DISCONNECT", "AUTOTHROTTLE_DISARM"];
			A.concat(D).forEach(n => k.interceptKey(n, false));                          /* le jeu n'a pas d'automanette a armer sur cet avion */
			const axes = ["AXIS_THROTTLE_SET", "AXIS_THROTTLE1_SET", "THROTTLE_AXIS_SET_EX1", "THROTTLE1_AXIS_SET_EX1"], poses = ["THROTTLE_SET", "THROTTLE1_SET"];
			const francs = ["THROTTLE_FULL", "THROTTLE_CUT", "THROTTLE_IDLE", "THROTTLE1_FULL", "THROTTLE1_CUT", "THROTTLE1_IDLE", "THROTTLE_FULL_EX1", "THROTTLE_CUT_EX1", "THROTTLE1_FULL_EX1", "THROTTLE1_CUT_EX1", "THROTTLE_10", "THROTTLE_20", "THROTTLE_30", "THROTTLE_40", "THROTTLE_50", "THROTTLE_60", "THROTTLE_70", "THROTTLE_80", "THROTTLE_90", "THROTTLE_REVERSE_THRUST_TOGGLE", "THROTTLE_REVERSE_THRUST_HOLD"];
			const pas = ["INCREASE_THROTTLE", "DECREASE_THROTTLE", "AXIS_THROTTLE_PLUS", "AXIS_THROTTLE_MINUS"]; ["THROTTLE", "THROTTLE1"].forEach(n => ["INCR", "DECR", "INCR_SMALL", "DECR_SMALL", "INCREASE_EX1", "DECREASE_EX1", "INCREASE_SMALL_EX1", "DECREASE_SMALL_EX1"].forEach(q => pas.push(n + "_" + q)));
			axes.concat(poses, francs, pas, ["AUTOPILOT_OFF"]).forEach(n => k.interceptKey(n, true));       /* ecoutes seulement : l'ordre du joueur passe toujours */
			ecoute("key_intercept", d => {
				const n = d.key;
				if (A.includes(n)) { this.recues += 1; if (this.e) { const a = this.at.active; this.at.touche(this.e); if (this.at.active && !a) { this.neuf(); } this.maj(0); } }
				/* AP/TRIM DISC au volant [p768] : notre volant envoie les deux ordres a la suite, un bouton de manche seulement AUTOPILOT_OFF ; un appui ne compte qu'une fois.
				   La base envoie aussi AUTOPILOT_OFF a la remise de gaz : l'automanette doit alors rester. On attend donc un instant pour voir si GA s'active.
				   Le selecteur AP/TRIMS quitte ON envoie lui aussi AUTOPILOT_OFF : un debrayage non normal qui vient de naitre n'est pas acquitte par le geste qui l'a cause */
				else if (D.includes(n)) { this.tOff = 0; if (this.tCoupe > 0) { return; } this.tCoupe = 0.3; this.at.coupe(); this.maj(0); }
				else if (n === "AUTOPILOT_OFF") { if (!(this.tCoupe > 0) && !(this.tGa > 0)) { this.tOff = 0.4; this.offVu = this.at.etat === "Disconnected" && this.at.tDeb > 0.5; } }
				else if (n === "AUTO_THROTTLE_TO_GA") { this.tGa = 1; this.tOff = 0; }
				else if (axes.includes(n)) { this.joueur(G.borner(((d.value0 || 0) + 16384) / 32768, 0, 1)); }
				else if (poses.includes(n)) { this.joueur(G.borner((d.value0 || 0) / 16384, 0, 1)); }
				else if (francs.includes(n)) { this.joueurForce(/CUT|IDLE/.test(n) ? 0 : /FULL/.test(n) ? 1 : /_\d\d$/.test(n) ? +n.slice(-2) / 100 : undefined); }
				else if (pas.includes(n)) { this.rappel = null; if (this.at.active) { this.tBruit = 0.3; this.main.touches += 1; if (this.main.touches >= 3) { this.joueurForce(); } } }
			});
		}));
	}
	/* la vraie manette du joueur a bouge : en dessous de 7 % de course, c'est un tremblement et la position du servomoteur est remise ; au-dela, la main l'emporte [E].
	   Au decollage le joueur finit son geste vers l'avant : seul un retour en arriere compte */
	joueur(x) {
		const M = this.main; M.der = x; if (!this.at.active) { M.ref = x; this.rappel = null; return; } if (M.ref === null) { M.ref = x; }
		const d = x - M.ref, avant = d > 0 && (this.at.mode === "TO" || this.at.depuis < 3);
		if (avant) { M.ref = x; } else if (Math.abs(d) > 0.07) { return this.joueurForce(); }
		this.tBruit = 0.3; this.pose(true);
	}
	/* engagement neuf : rien de l'engagement precedent ne doit rester, sinon l'ancienne position passe pour un geste */
	neuf() { this.main.ref = this.main.der; this.main.touches = 0; this.envoye = null; this.faux = this.saut = this.nSaut = 0; this.colle = false; }
	/* but : position demandee par une touche a coup unique. Un de nos ordres, deja parti, peut arriver apres elle et l'effacer : on la redonne alors une fois.
	   Tout geste suivant du joueur l'annule, ou la remplace si c'est une autre touche a coup unique */
	joueurForce(but) { if (this.at.active) { this.at.force(); this.envoye = null; this.colle = false; this.saut = this.nSaut = 0; this.maj(0); } this.rappel = but !== undefined && this.tParti > 0 ? { t: 0.5, but: but, env: this.parti } : null; this.main.ref = this.main.der; this.main.touches = 0; }
	pose(tout) {
		const l = this.at.levier; if (!this.at.active || l === null) { return; } if (!tout && this.envoye !== null && Math.abs(l - this.envoye) < 0.0004) { return; }
		this.envoye = l; this.ordre(l);
	}
	ordre(l) {
		this.parti = l; this.tParti = 0.5;
		const v = Math.round(l * 16384); if (this.cles) { const p = this.cles.triggerKey("THROTTLE1_SET", true, v); if (p && p.catch) { p.catch(() => { }); } } else { G.ecrire("K:THROTTLE1_SET", "number", v); }
	}
	lit(m) {
		const L = G.lire, alt = L("PRESSURE ALTITUDE", "feet"), E = this.e = Object.assign(this.e || {}, this.f);
		E.sol = L("SIM ON GROUND", "bool") > 0.5; E.agl = L("PLANE ALT ABOVE GROUND MINUS CG", "feet"); E.vz = L("VERTICAL SPEED", "feet per minute"); E.ias = L("AIRSPEED INDICATED:1", "knots"); E.mach = L("AIRSPEED MACH", "mach"); E.altPression = alt; E.altInd = L("INDICATED ALTITUDE:1", "feet"); E.altVoulue = L("AUTOPILOT ALTITUDE LOCK VAR:1", "feet");
		E.ecartIsa = L("AMBIENT TEMPERATURE", "celsius") - Math.max(-56.5, 15 - 0.0019812 * alt); E.couple = G.L("TRQ_PCT"); E.dispo = G.L("TRQ_DISPO") || 100; E.itt = G.L("ITT_C"); E.levier = L("GENERAL ENG THROTTLE LEVER POSITION:1", "percent") / 100;
		E.volets = L("TRAILING EDGE FLAPS LEFT ANGLE", "degrees"); E.train = Math.max(L("GEAR CENTER POSITION", "percent over 100"), L("GEAR LEFT POSITION", "percent over 100"), L("GEAR RIGHT POSITION", "percent over 100"));
		E.manuel = L("L:XMLVAR_SpeedIsManuallySet", "bool") > 0.5; E.selEnMach = L("AUTOPILOT MANAGED SPEED IN MACH", "bool") > 0.5; E.selIas = L("AUTOPILOT AIRSPEED HOLD VAR:1", "knots"); E.selMach = L("AUTOPILOT MACH HOLD VAR:1", "number");
		E.moteur = L("GENERAL ENG COMBUSTION:1", "bool") > 0.5 && G.L("FADEC_ETAT") === 4; E.courant = L("CIRCUIT ON:" + G.num("circuit", "Circuit_AP_CTRL"), "bool") > 0.5; E.trims = G.L("AP_TRIMS") === 2; E.servo = L("CIRCUIT ON:" + G.num("circuit", "Circuit_AP_SERVOS"), "bool") > 0.5 && E.trims;
		E.sep = G.L("SEPARATEUR") > 0.5; E.espOff = !!(m && m.espOff); return E;
	}
	/* appelee a chaque image par l'ecran central ; sur une touche, sans argument : l'affichage seul est refait */
	maj(dt, m) {
		const at = this.at;
		if (dt) {
			const t = G.lire("E:SIMULATION TIME", "second"), pas = this.t === null ? 0 : G.borner(t - this.t, 0, 0.25); this.t = t; const e = this.lit(m); e.dt = pas; if (!(pas > 0)) { return; }
			const actif = at.active; at.maj(e); this.main.touches = Math.max(0, this.main.touches - pas); if (at.active && !actif) { this.neuf(); }
			this.tBruit = Math.max(0, this.tBruit - pas); this.tCoupe = Math.max(0, this.tCoupe - pas); this.tGa = Math.max(0, this.tGa - pas); this.tParti = Math.max(0, this.tParti - pas);
			if (this.tOff > 0) { this.tOff -= pas; if (this.tOff <= 0) { this.tOff = 0; if (at.etat !== "Disconnected" || this.offVu) { this.tCoupe = 0.3; at.coupe(); } } }
			/* quel que soit le moyen (souris, touche, axe), une manette qui reste loin de la position envoyee est tenue par quelqu'un */
			if (at.active && this.envoye !== null) {
				const d = e.levier - this.envoye, avant = at.mode === "TO" && d > 0; this.faux = Math.abs(d) > 0.05 && !avant && !(this.tBruit > 0) ? this.faux + pas : 0;
				/* un saut d'une image a l'autre, ou l'inversion : un ordre unique du joueur, venu d'une commande que nous n'ecoutons pas ; il ne doit pas etre efface.
				   Confirme pendant 0,15 s et deux images, sans reposer la manette : le jeu peut montrer l'effet d'un axe qui tremble avant de nous donner sa touche */
				if (e.levier < -0.02 || ((this.colle || this.saut > 0) && Math.abs(d) > 0.07 && !avant && !(this.tBruit > 0))) { this.saut += pas; this.nSaut += 1; } else { this.saut = this.nSaut = 0; this.colle = Math.abs(d) < 0.03; }
				if (this.faux > 0.6 || (this.saut >= 0.15 && this.nSaut >= 2)) { this.joueurForce(); }
			}
			const r = this.rappel; if (r) { r.t -= pas; if (at.active || r.t <= 0) { this.rappel = null; } else if (Math.abs(e.levier - r.env) < 0.01) { if (Math.abs(r.but - r.env) > 0.002) { this.rappel = null; this.ordre(r.but); } } else if (Math.abs(e.levier - r.but) > 0.01) { this.rappel = null; } }          /* ailleurs : une main la tient */
			if (!at.active) { this.envoye = null; this.faux = this.saut = this.nSaut = 0; this.colle = false; }
			this.tPose += pas; if (this.tPose >= 0.05 && !(this.saut > 0)) { this.tPose = 0; this.pose(at.active && this.envoye !== null && Math.abs(e.levier - this.envoye) > 0.004); }
			if (m) { m.repere = this.repere(e); }
		}
		this.annonce();
	}
	/* index du cadran de couple [p769 a p772] : montee maximale ; en croisiere FMS, I blanc MXCR, I vert RCR, T blanc LRCR */
	repere(e) {
		const V = G.VERT; if (e.sol || !e.moteur) { return null; }
		if (e.vert === V.FLC && e.altVoulue > e.altInd + 150) { return { t: "I", v: G.coupleMontee(e.altPression, e.ecartIsa, e.ias, e.sep), c: "blanc" }; }
		if (!e.manuel && (e.vert === V.ALT || e.vert === V.CAP || e.vert === V.LVL) && !(G.vitesseFms(e) > 0)) { const p = e.sep ? "MXCR" : /^(RCR|MXCR|LRCR)$/.test(e.fmsProg) ? e.fmsProg : "RCR"; return { t: p === "LRCR" ? "T" : "I", v: G.coupleProgramme(p + (p === "MXCR" && e.sep ? "_S" : ""), e.altPression, e.ecartIsa), c: p === "RCR" ? "vert" : "blanc" }; }
		return null;
	}
	annonce() {
		/* debrayage normal : la base fait clignoter AT cinq secondes en jaune quand l'etat passe de On a Off ; Disconnected, en rouge, est garde au debrayage non normal [p768] */
		const a = this.at, st = a.etat === "Disconnected" && !a.attend ? "Off" : a.etat, s = [st, a.etat, a.arme, a.etat === "On" ? a.mode : "", a.ias, a.mach].join("|");
		if (s !== this.dit.s) {
			this.dit.s = s; const P = (n, v) => this.pub.pub(n, v, true, true), mode = a.etat === "On" ? a.mode : "";
			P("g3000_at_status", st); P("g3000_at_mode_armed", a.arme); P("g3000_at_mode_active", mode); P("g3000_at_target_ias", a.ias === null ? -1 : a.ias); P("g3000_at_target_mach", a.mach === null ? -1 : a.mach);
			P("g3000_at_fma_data", { status: st, armedMode: a.arme, activeMode: mode, isActiveModeFail: false, targetIas: a.ias, targetMach: a.mach });
			G.ecrireL("AT_ETAT", { Off: 0, Armed: 1, On: 2, Disconnected: 3 }[a.etat]); G.ecrireL("AT_MODE", ["", "TO", "CLIMB", "SPD", "RCR", "MXCR", "LRCR", "DESC", "PROT"].indexOf(mode));
		}
		if (a.refus !== this.dit.refus) { this.dit.refus = a.refus; G.ecrireL("AT_REFUS", a.refus); } if (this.recues !== this.dit.recues) { this.dit.recues = this.recues; G.ecrireL("AT_RECUES", this.recues); }
		if (a.voix !== this.dit.voix) {
			const id = "tbm960-automanette", P = (n, v) => this.pub.pub(n, v, true, false);
			if (a.voix === 1) { P("aural_alert_trigger", id); } else if (a.voix === 2) { P("aural_alert_activate", { uuid: id, repeat: true }); } else if (this.dit.voix) { P("aural_alert_deactivate", id); P("aural_alert_untrigger", id); }
			this.dit.voix = a.voix;
		}
	}
};

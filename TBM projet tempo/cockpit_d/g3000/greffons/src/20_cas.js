/* 20_cas.js : messages d'alarme (CAS) du TBM 960, relies a nos variables.
   Textes, couleurs et conditions : manuel du pilote, table relue dans cockpit/faits/faits_avionique_cas.json (pages citees).
   Une condition rend le niveau : 0 eteint, 1 blanc, 2 ambre, 3 rouge ; ou [gauche, droite] pour un message a suffixes L et R.
   d(nom, vrai) rend le nombre de secondes ecoulees depuis que « vrai » l'est. */
G.CLE_CAS = "tbm960-";
G.MESSAGES = (function () {
	const n = (v, c) => v ? c : 0, si = (v, c) => v === c ? c : 0, LR = ["L", "R"];
	return [
		/* rouges */
		["AURAL_WRN_FAIL", "AURAL WRN FAIL", (m, d) => n(d("audio", m.sansAudio) > 3, 3)],         /* p165 ; ici, boite audio sans courant : les alertes passent par elle (p621) */
		["CABIN_ALTITUDE", "CABIN ALTITUDE", m => m.casCabAlt],                                    /* p831 : plus de 10 000 ft */
		["CABIN_DIFF_PRESS", "CABIN DIFF PRESS", m => m.casCabDp],                                 /* p831 : plus de 6,4 psi */
		["DOOR", "DOOR", m => n(m.portes[0] > 0.01 || m.portes[1] > 0.01, 3)],                     /* p655, p658 : porte cabine ou pilote */
		["FADEC_FAIL", "FADEC FAIL", m => si(m.casFadec, 3)],                                      /* p744 ; variable reservee, encore jamais ecrite */
		["FUEL_CLOGGING", "FUEL CLOGGING", m => m.casFiltre],                                      /* p785 : ambre puis rouge */
		["FUEL_OFF", "FUEL OFF", m => n(!m.reservoir, 3)],                                         /* p781 */
		["FUEL_PRESS", "FUEL PRESS", m => m.casFuelP],                                             /* p785 : moins de 10 psi, tolerance 2 */
		["GEAR_UNSAFE", "GEAR UNSAFE", m => n(m.trainFaux, 3)],                                    /* p723 */
		["HOMESAFE_RQST", "HOMESAFE RQST", m => m.casHomesafe],                                    /* p882 */
		["ITT", "ITT", m => si(m.casItt, 3)],                                                      /* p752 */
		["NG", "NG", m => si(m.casNg, 3)],                                                         /* p752 */
		["O2_CYL_CLOSED", "O2 CYL CLOSED", m => n(m.casO2, 3)],                                    /* p157, p840 : robinet de la bouteille ferme ; variable CAS_O2_CYL reservee */
		["OIL_PRESS", "OIL PRESS", m => m.casHuileP],                                              /* p753, p754 */
		["OIL_TEMP", "OIL TEMP", m => m.casHuileT],                                                /* p754 */
		["PARK_BRAKE", "PARK BRAKE", m => n(m.parc, 3)],                                           /* p733 */
		["PRESSU_OFF", "PRESSU OFF", m => m.casPressu],                                            /* p831 */
		["PROP", "PROP", m => si(m.casProp, 3)],                                                   /* p753 */
		/* ambres */
		["AFRM_DEICE_FAIL", "AFRM DEICE FAIL", m => m.casBoudins],                                 /* p864 */
		["AP_ON_YD_OFF", "AP ON YD OFF", (m, d) => n(d("yd", m.ap && !m.yd) > 1, 2)],              /* p256 */
		["AUTO_SEL", "AUTO SEL", m => n(m.selMode !== "AUTO", 2)],                                 /* p784, p786 */
		["AUX_BP_ON", "AUX BP ON", m => n(m.pompe, 2)],                                            /* p785 */
		["BAT_AMP", "BAT AMP", (m, d) => n(d("bat", m.sol && m.battA > 50) > 1, 2)],               /* p228 : plus de 50 A au sol */
		["BAT_OFF", "BAT OFF", m => n(!m.batOn, 2)],                                               /* p807 */
		["CARGO_DOOR", "CARGO DOOR", m => n(m.portes[2] > 0.01, 2)],                               /* p659 */
		["CHIP", "CHIP", m => m.casChip],                                                          /* p755 */
		["ECS_DEGRADED", "ECS DEGRADED", m => m.casEcs],                                           /* p831 */
		["ENG_PROT_ACTIVE", "ENG PROT ACTIVE", m => m.casEngprot],                                 /* p743 */
		["ESP_DEGRADED_AOA", "ESP DEGRADED AOA", (m, d) => n(d("aoa", !m.cAoa) > 3 && !m.espPanne, 2)],   /* p254 : ici, sonde d'incidence sans courant */
		["ESP_DEGRADED_IAS", "ESP DEGRADED IAS", (m, d) => n(d("adc", !m.cAdc1 && !m.cAdc2) > 3 && !m.espPanne, 2)],   /* p253 : ici, les deux centrales anemometriques sans courant */
		["ESP_FAIL", "ESP FAIL", m => n(m.espPanne, 2)],                                           /* p252 : ici, centrales d'attitude ou servos sans courant */
		["EXCEEDANCE", "EXCEEDANCE", m => m.casExceed],                                            /* p755 */
		["FADEC_FAULT", "FADEC FAULT", m => si(m.casFadec, 2)],                                    /* p743 */
		["FEATHER_MISMATCH", "FEATHER MISMATCH", m => m.casDrapeau],                               /* p764 */
		["FUEL_IMBALANCE", "FUEL IMBALANCE", (m, d) => n(d("ecart", Math.abs(m.carbG - m.carbD) > 15 && !(m.sansMesure & 12)) > 30, 2)],  /* p786 : plus de 15 USG pendant 30 s */
		["FUEL_LOW", "FUEL LOW", m => [n(m.carbG <= 9, 2), n(m.carbD <= 9, 2)], LR],               /* p786 : 9 USG ou moins */
		["GPU_DOOR", "GPU DOOR", m => n(m.portes[4] > 0.01, 2)],                                   /* p807 */
		["GWX_FAIL", "GWX FAIL", (m, d) => n(d("radar", !m.cRadar) > 3, 2)],                       /* p270 : ici, radar sans courant */
		["ICE_DETECTED", "ICE DETECTED", m => si(m.casGivre, 2)],                                  /* p863 */
		["ICE_DETECTION_FAIL", "ICE DETECTION FAIL", m => m.casGivrePanne],                        /* p863 */
		["IGNITION", "IGNITION", m => n(m.allumage, 2)],                                           /* p756 */
		["INERT_SEP_FAIL", "INERT SEP FAIL", m => si(m.casSep, 2)],                                /* p760 : pas a fond apres 50 s */
		["ITT_HI", "ITT HI", m => si(m.casItt, 2)],                                                /* p753 */
		["LDG_GEAR_UP", "LDG GEAR UP", m => n(m.casTrain, 2)],                                     /* p727 */
		["LOW_VOLTAGE", "LOW VOLTAGE", (m, d) => n(d("volt", m.battV > 1 && m.battV < 26) > 2, 2)],/* p231, p807 : moins de 26 V */
		["MAIN_GEN", "MAIN GEN", m => n(!m.genPri, 2)],                                            /* p807 */
		["NP_2000_MAX", "NP 2000 MAX", m => m.casNp2000],                                          /* p745 */
		["PITOT_HT_ON", "PITOT HT ON", m => [n(m.casPitotChaud & 1, 2), n(m.casPitotChaud & 2, 2)], LR],   /* p866 */
		["PITOT_NO_HT", "PITOT NO HT", m => [n(m.casPitotFroid & 1, 2), n(m.casPitotFroid & 2, 2)], LR],   /* p866 */
		["PRESSU_BACKUP", "PRESSU BACKUP", m => m.casSecours],                                     /* p831 */
		["PROP_DEICE_FAIL", "PROP DEICE FAIL", m => m.casHelice],                                  /* p865 */
		["PROP_DEICE_ON", "PROP DEICE ON", m => m.casHeliceSol],                                   /* p865 */
		["SET_PWR_TO_IDLE", "SET PWR TO IDLE", (m, d) => n(d("ralenti", m.etat === 2 && m.modeMoteur && !m.manetteRalenti) > 0.5, 2)],  /* p334 */
		["STALL_HEAT_ON", "STALL HEAT ON", m => m.casPaletteChaude],                               /* p866 */
		["STALL_NO_HEAT", "STALL NO HEAT", m => m.casPalette],                                     /* p866 */
		["TRAFFIC_FAIL", "TRAFFIC FAIL", (m, d) => n(d("trafic", !m.cTrafic) > 3, 2)],             /* p272 : ici, systeme sans courant */
		["USE_OXYGEN_MASK", "USE OXYGEN MASK", m => m.casOxy],                                     /* p840 */
		["VACUUM_LOW", "VACUUM LOW", m => m.casVide],                                              /* p858 */
		["XPDR1_FAIL", "XPDR1 FAIL", (m, d) => n(d("xp1", !m.cXpdr1) > 3, 2)],                     /* p268 : ici, sans courant */
		["XPDR2_FAIL", "XPDR2 FAIL", (m, d) => n(d("xp2", !m.cXpdr2) > 3, 2)],
		/* blancs */
		["ABORTING_START", "ABORTING START", m => m.casAbort],                                     /* p757 */
		["ESP_OFF", "ESP OFF", m => n(m.espOff, 1)],                                               /* p766 : protection coupee par le pilote */
		["FEATHER_SECURED", "FEATHER SECURED", m => m.casDrapeauOk],                               /* p764 */
		["INERT_SEP_ON", "INERT SEP ON", m => si(m.casSep, 1)],                                    /* p760 */
		["NO_ICE_DETECTED", "NO ICE DETECTED", m => si(m.casGivre, 1)],                            /* p863 */
		["STARTER", "STARTER", m => n(m.starter, 1)]                                               /* p758 */
	];
})();
/* compare les conditions cinq fois par seconde et n'envoie que les changements.
   Avion charge moteur en marche : la cabine, le vide et les pompes mettent une vingtaine de secondes a s'etablir [lu dans le jeu]. Les messages attendent alors 25 s, et 3 s
   apres la prise en main ; ceux qui restent entrent deja vus, comme le fait le jeu a la mise sous tension. Avion froid : deux secondes seulement. */
G.MoteurCas = class {
	constructor(envoi, enJeu) { this.envoi = envoi; this.enJeu = enJeu || (() => true); this.age = 0; this.main = 0; this.lance = false; this.ouvert = false; this.e = {}; this.D = {}; this.dt = 0; this.t = 0; this.s = 0; this.n = 0; this.d = (nom, vrai) => (this.D[nom] || (this.D[nom] = new G.Duree())).maj(vrai, this.dt); G.MESSAGES.forEach(q => envoi.inscrire(G.CLE_CAS + q[0], q[1], q[3])); }
	un(cle, suf, n) {
		const c = cle + (suf || ""), av = this.e[c] || 0; n = Math.round(G.borner(Number(n) || 0, 0, 3)); if (n === av) { return; }
		if (av) { this.envoi.mettre(cle, suf, av, false); } if (n) { this.envoi.mettre(cle, suf, n, true, this.muet || this.silence); } this.e[c] = n;
	}
	maj(m, dt) {
		this.t += dt; if (this.t < 0.2) { return; } this.dt = this.t; this.s += this.t; this.t = 0;
		m.espPanne = this.d("esp", (!m.cAhrs1 && !m.cAhrs2) || !m.cApCtrl || !m.cApServos) > 3 ? 1 : 0;
		if (!this.ouvert) { this.age += this.dt; this.main = this.enJeu() ? this.main + this.dt : 0; if (this.age < 10 && m.etat === 4) { this.lance = true; } }
		const pret = this.ouvert || (this.lance ? this.age >= 25 && this.main >= 3 : this.age >= 2); this.muet = pret && !this.ouvert && this.lance; this.ouvert = pret;
		G.MESSAGES.forEach(q => { const r = q[2](m, this.d), cle = G.CLE_CAS + q[0]; if (!pret) { return; } if (q[3]) { q[3].forEach((s, i) => this.un(cle, s, r[i])); } else { this.un(cle, "", r); } });
		if (this.s >= 1) { this.s = 0; this.n = (this.n + 1) % 100000; G.ecrireL("CAS_PRET", this.n + 1); }      /* battement attendu par la zone comportements */
	}
};
/* envoi vers le moteur d'alarmes du G3000 (celui de la page de base : un seul pour tout le poste) */
G.EnvoiCas = class {
	constructor(sdk, bus) { this.p = bus.getPublisher(); this.r = new sdk.CasRegistrationManager(bus); const A = sdk.AnnunciationType; this.N = [0, A.Advisory, A.Caution, A.Warning]; }
	inscrire(cle, t, suf) { const d = { uuid: cle, message: t }; if (suf) { d.suffixes = suf; } this.r.register(d); }
	mettre(cle, suf, n, oui, vu) { const k = { uuid: cle }, d = { key: k, priority: this.N[n] }; if (suf) { k.suffix = suf; } if (oui && vu) { d.initialAcknowledge = true; } this.p.pub(oui ? "cas_activate_alert" : "cas_deactivate_alert", d, true, false); }
};
/* liste triee du moteur de base, mise sous la forme que lit la bande : { t, n, a } */
G.listeCas = function (sdk, casSystem) {
	const A = sdk.AnnunciationType, L = casSystem.casActiveMessageSubject.getArray(), r = [];
	for (let i = 0; i < L.length; i++) { const c = L[i], s = c.suffixes && c.suffixes.length ? " " + c.suffixes.join("-") : ""; r.push({ t: c.message + s, n: c.priority === A.Warning ? 3 : c.priority === A.Caution ? 2 : 1, a: c.acknowledged ? 1 : 0 }); }
	return r;
};
/* hors du jeu : meme classement que le moteur de base (niveau, puis le plus recent en haut), pour nos pages d'essai */
G.EnvoiEssai = class {
	constructor() { this.D = {}; this.L = []; this.h = 0; }
	inscrire(cle, t, suf) { this.D[cle] = { t: t, suf: suf }; }
	mettre(cle, suf, n, oui, vu) {
		const i = this.L.findIndex(x => x.cle === cle && x.n === n), x = this.L[i];
		if (oui) { if (x) { if (suf && x.suf.indexOf(suf) < 0) { x.suf.push(suf); x.suf.sort(); } x.a = x.a && vu ? 1 : 0; x.h = ++this.h; } else { this.L.push({ cle: cle, n: n, a: vu ? 1 : 0, h: ++this.h, suf: suf ? [suf] : [] }); } }
		else if (x) { x.suf = x.suf.filter(s => s !== suf); if (!x.suf.length) { this.L.splice(i, 1); } }
	}
	acquitte() { this.L.forEach(x => { x.a = 1; }); }
	liste() { return this.L.slice().sort((a, b) => b.n - a.n || b.h - a.h).map(x => ({ t: this.D[x.cle].t + (x.suf.length ? " " + x.suf.join("-") : ""), n: x.n, a: x.a })); }
};

/* 91_mfd.js : greffon de l'ecran central. Il porte la bande moteur, les messages, nos quatre pages, les distances de piste et les protections */
class Tbm960Mfd extends mfd.AbstractG3000MfdPlugin {
	onInstalled() { G.statut(this.binder.bus, common, "mfd"); G.style(G.ADRESSE); G.styleDepart(); this.depart = new G.Depart(this.binder.bus, "mfd", String(common.G3000Version && common.G3000Version.VERSION || "?")); this.sansCap = new G.SansCap(this.binder.bus); this.lec = new G.Lecture("MFD"); this.etat = { m: this.lec.m, vues: new Set() }; this.bande = null; this.commandes = new G.Commandes(this.binder.bus); G.sur("listes", () => { this.listes = new G.Listes(this.binder.bus, common); })(); }
	onInit() {
		const b = this.binder, m = this.lec.m, cas = new G.MoteurCas(new G.EnvoiCas(sdk, b.bus), G.enJeu(sdk)), dest = new G.Destination(sdk, b.fms, b.facLoader), lum = new G.Luminosite(), lent = new G.Cadence(1), cinq = new G.Cadence(0.2), esp = common.EspUserSettings ? common.EspUserSettings.getManager(b.bus).getSetting("espEnabled") : { value: true };
		const defile = new G.Defile(), pub = b.bus.getPublisher(), sons = new G.Sons(); let sens = -1; m.casDepuis = 0; this.source = new G.SourceDepart(sdk, pub, G.enJeu(sdk));
		G.ecouteDefile(b.bus, [1, 2], s => { if (this.bande) { m.casDepuis = G.borner(m.casDepuis + s, 0, Math.max(0, m.cas.length - this.bande.casMax)); } });
		G.sur("sons", () => sons.branche())(); G.boucle(b.bus, "sons", dt => sons.maj(dt, m.sansAudio || this.depart.muet()));
		G.boucle(b.bus, "ecran central", dt => {
			this.lec.maj(dt); m.espOff = esp.value === false ? 1 : 0; cas.silence = this.depart.muet(); cas.maj(m, dt);
			if (cinq.maj(dt)) {
				m.cas = G.listeCas(sdk, b.casSystem); lum.maj(0.2); this.source.maj();
				if (this.bande) {
					const p = this.bande.casMax; m.casDepuis = defile.maj(m.cas, m.casDepuis, p); const s = (m.casDepuis > 0 ? 2 : 0) + (m.cas.length - p > m.casDepuis ? 1 : 0);
					if (s !== sens) { sens = s; [1, 2].forEach(n => { pub.pub("cas_scroll_up_enable_" + n, s > 1, true, true); pub.pub("cas_scroll_down_enable_" + n, s % 2 === 1, true, true); }); }
				}
			}
			if (lent.maj(dt)) { this.lec.fms = dest.maj(); this.lec.ecritLfe(); }
			if (this.bande) { this.bande.maj(m, dt); }
		});
		/* copie de secours de la memoire du poste */
		G.sur("memoire du poste", () => { const me = this.memoire = new G.Memoire(G.magasinJeu(sdk, "TBM960_MEMOIRE_POSTE")); G.boucle(b.bus, "memoire du poste", dt => me.maj(dt)); })();
		/* automanette : sa boucle a elle, une erreur ici n'arrete ni la bande moteur ni les messages */
		G.sur("automanette", () => { const at = this.automanette = new G.AutomanetteJeu(sdk, common, b.bus); G.boucle(b.bus, "automanette", dt => at.maj(dt, m)); })();
		G.sur("radar", () => { const rv = this.radar = new G.RadarVol(common, b.bus); G.boucle(b.bus, "radar", dt => rv.maj(dt)); })();
		G.sur("moteur du radar", () => { this.imagesRadar = G.moteurRadar(common, b.bus, "mfd"); })();
	}
	renderEis() { return G.hote(sdk, "position:absolute;left:0px;top:0px;width:280px;height:800px;background:#000;overflow:hidden", e => { this.bande = new G.Bande(e); }); }
	registerDisplayPaneViews(fabrique) { G.inscritVues(sdk, common, fabrique, this.etat); }
	/* a la mise sous tension : carte a gauche, trafic a droite (guide Garmin du TBM 930, p. 32, et film du 960) */
	getDisplayPanePowerOnOptions() { const I = common.DisplayPaneIndex, k = {}; k[I.LeftMfd] = { displayKey: "navigation-map" }; k[I.RightMfd] = { displayKey: "traffic-map" }; return { powerOnViewKeys: k }; }
	getToldModule() { return G.moduleTold(sdk); }
	/* protections de vol : tangage, roulis, grande vitesse et incidence [p252]. Le manuel du 960 n'en donne pas les seuils. Roulis 45 et 30, tangage + 20 et - 22 :
	   ceux du 930 [E]. Grande vitesse : au-dela de VMO, 266 kt [p38], effort croissant puis constant [E]. Incidence : 0,90 du chemin entre portance nulle et
	   decrochage, comme les chiffres rouges de l'ecran pilote [E]. Le jeu prend le tangage positif vers le bas : un effort negatif leve le nez.
	   La force n'agit sur les commandes que si les gabarits ESP sont poses dans le modele (voir CONCEPTION.md).
	   Une classe absente d'un G3000 plus ancien est laissee de cote : une exception ici arreterait l'ecran central. */
	getEspDefinition() {
		const L = sdk.MathUtils.lerp, C = sdk.MathUtils.clamp, g = garmin, F = [], pose = (K, id, o) => { if (typeof K === "function") { F.push(() => new K(id, o)); } }, inc = this.inc = { e: NaN, d: NaN, s: NaN };
		pose(g.EspRollModule, "roll", { engageRoll: 45, disengageRoll: 30, canEngageWhenAglInvalid: true, getForceToApply: d => -Math.sign(d.roll) * L(Math.abs(d.roll), 30, 60, 0.1, 0.3, true, true) });
		pose(g.EspPitchModule, "pitch-up", { exceedDirection: "up", engagePitch: -20, disengagePitch: -15, canEngageWhenAglInvalid: false, getForceToApply: d => C(L(d.pitch, -15, -25, 0.1, 0.3, true, true) - 0.02 * d.pitchRate, 0.1, 0.3) });
		pose(g.EspPitchModule, "pitch-down", { exceedDirection: "down", engagePitch: 22, disengagePitch: 12, canEngageWhenAglInvalid: true, getForceToApply: d => C(L(d.pitch, 12, 27, -0.1, -0.3, true, true) - 0.02 * d.pitchRate, -0.3, -0.1) });
		pose(g.EspAirspeedModule, "vitesse", { exceedDirection: "high", engageIas: 268, disengageIas: 264, canEngageWhenAglInvalid: true, getForceToApply: d => C(L(d.ias, 264, 281, -0.1, -0.3, true, true) - 0.02 * d.pitchRate, -0.3, -0.05) });
		pose(g.EspAoaModule, "incidence", { engageAoa: { get: () => inc.e }, disengageAoa: { get: () => inc.d }, canEngageWhenAglInvalid: false, getForceToApply: d => C(L(d.aoa, inc.d, inc.s, 0.1, 0.3, true, true) - 0.02 * d.pitchRate, 0.05, 0.3) });
		if (!F.length) { return undefined; }
		return { armAglThreshold: 220, disarmAglThreshold: 200, canArmWhenAglInvalid: true, armMinPitchLimit: -50, armMaxPitchLimit: 50, armRollLimit: 75, pitchAxisMaxForceUp: 0.3, pitchAxisMaxForceDown: 0.3, rollAxisMaxForce: 0.3, engagementTimeWindow: 20, omitControlInputManager: true, moduleFactories: F };
	}
	/* seuils d'incidence, en degres : portance nulle et decrochage du vol simule, relus chaque seconde (ils changent avec les volets) */
	majIncidence() { const z = G.lire("ZERO LIFT ALPHA", "degrees"), s = G.lire("STALL ALPHA", "degrees"), i = this.inc; if (!i) { return; } if (s > z + 1) { i.e = z + 0.9 * (s - z); i.d = z + 0.85 * (s - z); i.s = s; } else { i.e = i.d = i.s = NaN; } }
	onEspCreated(esp) {
		const bus = this.binder.bus, pub = bus.getPublisher(), M = garmin.EspOperatingMode, av = {}, dit = (n, v) => { if (!(av[n] === v || (av[n] !== av[n] && v !== v)) || !(n in av)) { av[n] = v; pub.pub(n, v, true, true); } };
		esp.pitchAxisForce.sub(f => G.ecrire("L:1:Esp_Pitch_Control_Axis_Force", "number", -f), true); esp.rollAxisForce.sub(f => G.ecrire("L:1:Esp_Roll_Control_Axis_Force", "number", -f), true);
		const c = new G.Cadence(0.1), l = new G.Cadence(1);
		G.boucle(bus, "protections", dt => {
			if (l.maj(dt)) { this.majIncidence(); }
			if (!c.maj(dt)) { return; } esp.setFailed(!!this.lec.m.espPanne); const r = esp.getModule("roll"), a = r && esp.operatingMode.get() === M.Armed ? r.getEngageData() : null;
			dit("tbm960_esp_roulis_gauche", a ? (a.engageMode === "left" ? a.disengageRoll : a.engageRoll) : NaN); dit("tbm960_esp_roulis_droite", a ? (a.engageMode === "right" ? a.disengageRoll : a.engageRoll) : NaN);
		});
	}
}
sdk.registerPlugin(G.protege(Tbm960Mfd, ["onInstalled", "onInit", "renderEis", "registerDisplayPaneViews", "getDisplayPanePowerOnOptions", "getToldModule", "getEspDefinition", "onEspCreated"]));

/* 57_memoire.js : copie de secours de la memoire du poste. Le jeu range lui-meme les variables MEM_* ([LocalVars_EX1], fichier state.cfg), mais il lui arrive de ne pas le faire quand on quitte
   sans changer de vol. L'ecran central les note donc aussi, au plus toutes les trois secondes et seulement si elles changent. Au depart suivant, si sa note vient d'un vol plus recent que celle du jeu,
   il la repose ; les automatismes AUTO_MEMOIRE du poste (comportements/outils/memoire_poste.py) font le reste. Liste et version : 56_table_memoire.js, ecrit par outils/assemble.py. */
G.Memoire = class {
	constructor(magasin) { this.magasin = magasin; this.t = 0; this.vu = 0; this.decide = false; this.pose = false; this.note = ""; }
	lit() { try { const r = JSON.parse(this.magasin.lit() || "null"); return r && r.v === G.MEM.version && Array.isArray(r.x) && r.x.length === G.MEM.noms.length && r.x.every(x => typeof x === "number" && isFinite(x)) && r.n > 0 ? r : null; } catch (e) { return null; } }
	ecrit(n, v) { return Promise.resolve(SimVar.SetSimVarValue(G.PRE + n, "number", v)); }
	maj(dt) {
		this.t += dt; if (this.t < 1 || this.pose) { return; } this.t = 0;
		const T = G.L("MEM_T"), ok = G.L("MEM_OK"), n = G.L("MEM_N"), n0 = G.L("MEM_N0"), chaud = G.L("MEM_CHAUD"), js = G.L("MEM_JS"), rep = G.L("MEM_REPRISE"), marche = G.lire("GENERAL ENG COMBUSTION:1", "Bool");
		if (T <= 45 || (ok !== G.MEM.version && ok !== G.MEM.version + 10)) { this.vu = 0; return; } if (++this.vu < 2) { return; }
		if (!this.decide) {
			this.decide = true; const r = js ? null : this.lit(); G.ecrireL("MEM_JS", 1);
			if (r && r.n > n0 && T < 250 && !chaud && !marche) { this.repose(r); return; }
		}
		if (this.vu < 4 || rep === 1 || rep === 2 || G.L("MEM_PAUSE")) { return; }
		const x = G.MEM.noms.map(k => Math.round(G.L(k) * 1000) / 1000), s = JSON.stringify({ v: G.MEM.version, n, x });
		if (s !== this.note) { this.note = s; this.magasin.ecrit(s); this.vu = 1; }
	}
	/* pause d'abord, pour que le poste ne range rien par-dessus ; MEM_OK en dernier : c'est lui qui fait reprendre les positions */
	repose(r) {
		this.pose = true; const fin = () => { this.pose = false; this.vu = 0; };
		this.ecrit("MEM_PAUSE", 1).then(() => Promise.all(G.MEM.noms.map((k, i) => this.ecrit(k, r.x[i])))).then(() => this.ecrit("MEM_OK", G.MEM.version)).then(fin, fin);
	}
};
/* rangement durable du jeu */
G.magasinJeu = function (sdk, cle) {
	if (typeof GetStoredData === "function" && typeof SetStoredData === "function") { return { lit: () => GetStoredData(cle), ecrit: s => SetStoredData(cle, s) }; }
	return { lit: () => sdk.DataStore.get(cle), ecrit: s => sdk.DataStore.set(cle, s) };
};

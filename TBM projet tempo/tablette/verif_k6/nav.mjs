/* Vrai Edge sans fenetre, en temps reel (pas d'horloge virtuelle). usage : node navigateur.mjs requete "expression JS" [secondes]. Le serveur 8971 doit tourner. N'arrete que l'Edge qu'il a lance. */
import { spawn } from "node:child_process";
const [, , q, js, s] = process.argv, port = 9793, dors = ms => new Promise(r => setTimeout(r, ms));
const E = spawn("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", ["--headless=new", "--no-first-run", "--disable-sync", "--disable-extensions", "--user-data-dir=H:/TBM 980/TBM 960/TBM projet tempo/tablette/verif_k6/_profil_edge", "--window-size=1464,984", "--remote-debugging-port=" + port, "http://127.0.0.1:8993/?" + q], { stdio: "ignore" });
let ws, n = 0; const att = {};
const dit = (m, p) => new Promise(r => { att[++n] = r; ws.send(JSON.stringify({ id: n, method: m, params: p })); });
try {
	let c; for (let i = 0; i < 60 && !c; i++) { await dors(500); try { c = (await (await fetch("http://127.0.0.1:" + port + "/json")).json()).find(x => x.type === "page" && x.url.includes("8993")); } catch (e) { } }
	ws = new WebSocket(c.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; }); ws.onmessage = m => { const d = JSON.parse(m.data); if (att[d.id]) { att[d.id](d.result); } };
	const ev = async x => { const r = await dit("Runtime.evaluate", { expression: x, awaitPromise: true, returnByValue: true }); return r.exceptionDetails ? "ERREUR " + JSON.stringify(r.exceptionDetails).slice(0, 600) : r.result.value; };
	for (let i = 0; i < 80 && !/pret|erreur/.test(await ev("document.title")); i++) { await dors(500); }
	const r = await Promise.race([ev(js), dors(1000 * (s || 50)).then(() => "TROP LONG")]); console.log(typeof r === "string" ? r : JSON.stringify(r, null, 1));
	await Promise.race([dit("Browser.close"), dors(2000)]);
} catch (e) { console.log("echec", e); } finally { E.kill(); process.exit(0); }

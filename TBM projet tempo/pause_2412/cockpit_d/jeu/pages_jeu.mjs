// pages_jeu.mjs [filtre] [secondes] : passe en revue les pages d'ecran ouvertes dans le jeu (port 19999 du mode developpeur) : taille, elements, notre greffon present, messages d'erreur
import http from "node:http";
const filtre = new RegExp(process.argv[2] || "WTG3000|TBM960|Secours|Tablette", "i"), duree = 1000 * Number(process.argv[3] || 3);
const lire = u => new Promise((ok, non) => http.get(u, r => { let s = ""; r.on("data", d => s += d); r.on("end", () => ok(s)); }).on("error", non));
const liste = JSON.parse(await lire("http://127.0.0.1:19999/pagelist.json"));
console.log(liste.length + " pages ouvertes : " + liste.map(p => p.id + " " + p.title).join(" | ").slice(0, 1500));
const expr = `(() => { const t = document.querySelectorAll('.tbm'); return JSON.stringify({ titre: document.title, adresse: String(location.href).slice(0, 160), taille: innerWidth + 'x' + innerHeight, elements: document.querySelectorAll('*').length, greffon: !!document.getElementById('tbm960-style'), boites_tbm: t.length, visibles: [...t].filter(e => e.offsetParent !== null || e.getClientRects().length).length }); })()`;
const un = p => new Promise(ok => { const ws = new WebSocket(`ws://127.0.0.1:19999/devtools/page/${p.id}`), msg = new Map(); let val = null;
  const fin = () => { try { ws.close(); } catch (e) { } ok({ p, val, msg }); }; const t = setTimeout(fin, duree + 3000);
  ws.onopen = () => { ws.send(JSON.stringify({ id: 1, method: "Console.enable", params: {} })); ws.send(JSON.stringify({ id: 2, method: "Runtime.evaluate", params: { expression: expr, returnByValue: true } })); };
  ws.onmessage = m => { let d; try { d = JSON.parse(m.data); } catch (e) { return; } if (d.method === "Console.messageAdded") { const x = d.params.message, c = `[${x.level}] ${String(x.text).slice(0, 260)} (${String(x.url || "").split("/").pop()}:${x.line || ""})`; msg.set(c, (msg.get(c) || 0) + 1); } if (d.id === 2) { val = d.result && d.result.result ? d.result.result.value : JSON.stringify(d); clearTimeout(t); setTimeout(fin, duree); } };
  ws.onerror = () => { clearTimeout(t); fin(); }; });
for (const p of liste.filter(p => filtre.test(p.title + " " + (p.url || "")))) { const r = await un(p); console.log("\n== " + p.id + " " + p.title + "\n   " + r.val); let n = 0; for (const [c, k] of r.msg) if (/error|warn/i.test(c) || /TBM960/.test(c)) { if (++n <= 12) console.log("   " + (k > 1 ? k + " x " : "") + c); } console.log("   messages : " + r.msg.size + (n > 12 ? ", " + n + " a regarder" : "")); }
process.exit(0);

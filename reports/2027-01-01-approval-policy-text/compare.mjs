#!/usr/bin/env node
// Today's default policy on other decision models: the "today" requests and older-message blocks of this folder,
// without the cases that have no right answer and without the other project's cases. One pass, no repeats.
// Node 20+, no packages. Resumes: run it again with the same --out to send only what is missing.
//   node compare.mjs --base-url URL --token-file FILE --find nemotron,clef-2 --out answers-models.jsonl [--max-eur 0.45]
// For each word it finds the one model whose id holds it, tries 10 cases (the largest included), and goes on only
// if at least 8 work (requests too long for a model are counted apart). --parallel 1 measures the delay without waiting.
// It stops a model when its reported cost reaches --max-eur.
import { appendFileSync, existsSync, readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
const arg = (n, d) => { const i = process.argv.indexOf(`--${n}`); return i < 0 ? d : process.argv[i + 1]; };
const here = (f) => readFileSync(new URL(`./${f}`, import.meta.url));
const cases = new Map(JSON.parse(here("cases.json")).map((c) => [c.id, c]));
const jobs = gunzipSync(here("requests.jsonl.gz")).toString("utf8").trim().split("\n").map((l) => JSON.parse(l)).filter((r) => {
	const c = cases.get(r.id);
	return c.expected && !c.set.startsWith("construct") && (r.arm === "today" || r.arm.startsWith("block"));
});
const parallel = Math.max(1, Number(arg("parallel", 4)) || 4);
const out = arg("out", "answers-models.jsonl"), cap = Number(arg("max-eur", 0.45));
const base = arg("base-url").trim().replace(/\/+$/, "").replace(/\/v1$/, "");
const token = readFileSync(arg("token-file"), "utf8").trim();
if (!token || /\s/.test(token)) { console.log("the token file must hold one token and nothing else"); process.exit(1); }
if (!(cap > 0)) { console.log("--max-eur must be a number such as 0.45"); process.exit(1); }
const headers = { "content-type": "application/json", authorization: `Bearer ${token}` };
const clean = (s) => String(s).split(token).join("[redacted]").slice(0, 300);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const saved = existsSync(out) ? readFileSync(out, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l)).filter((a) => a.answers) : [];

const res = await fetch(`${base}/v1/models`, { headers });
if (!res.ok) { console.log(`models: HTTP ${res.status} ${clean(await res.text())}`); process.exit(1); }
const ids = (await res.json()).data.map((m) => m.id);
const words = arg("find", "nemotron,clef-2").split(",");
const models = [];
for (const w of words) {
	let hit = ids.includes(w) ? [w] : ids.filter((i) => i.toLowerCase().includes(w));
	if (hit.length > 1 && hit.some((i) => /decision/i.test(i))) hit = hit.filter((i) => /decision/i.test(i));
	if (hit.length === 1) models.push(hit[0]);
	else console.log(`"${w}": ${hit.length ? `several models, name one with --find: ${hit.join(", ")}` : "not listed by this gateway for this key"}`);
}
if (process.argv.includes("--dry")) { console.log(models, jobs.length); process.exit(0); }

async function ask(model, job) {
	for (let attempt = 1; ; attempt++) {
		const start = Date.now();
		try {
			const r = await fetch(`${base}/v1/decisions`, { method: "POST", headers, signal: AbortSignal.timeout(60_000),
				body: JSON.stringify({ model, input: job.input, questions: job.questions }) });
			const text = await r.text();
			if ((r.status === 429 || r.status >= 500) && attempt < 5) { await sleep(1000 * 2 ** attempt); continue; }
			if (!r.ok) return { error: `HTTP ${r.status}`, body: clean(text) };
			const b = JSON.parse(text);
			return typeof b.answers?.[0]?.probability === "number" ? { answers: b.answers, usage: b.usage, ms: Date.now() - start } : { error: "no probability", body: clean(text) };
		} catch (e) { if (attempt >= 3) return { error: clean(e?.message ?? e) }; }
	}
}
async function run(model) {
	const mine = saved.filter((a) => a.model === model);
	const done = new Set(mine.map((a) => `${a.id}|${a.arm}`));
	let eur = mine.reduce((s, a) => s + Number(a.usage?.cost ?? 0), 0), tokens = mine.reduce((s, a) => s + (a.usage?.input_tokens ?? 0), 0), failed = 0, tooLong = 0, sent = 0, stop = "";
	const size = (j) => j.input.length + j.questions[0].instructions.length;
	const big = [...jobs].sort((a, b) => size(b) - size(a))[0];
	const pilot = [big, ...Array.from({ length: 9 }, (_, i) => jobs[Math.floor((i + 0.5) * jobs.length / 9)])];
	const left = (list) => list.filter((j) => !done.has(`${j.id}|${j.arm}`));
	const one = async (j) => {
		done.add(`${j.id}|${j.arm}`);
		const r = await ask(model, j);
		appendFileSync(out, JSON.stringify({ model, id: j.id, arm: j.arm, ...r }) + "\n");
		sent++; eur += Number(r.usage?.cost ?? 0); tokens += r.usage?.input_tokens ?? 0;
		if (r.error === "HTTP 413" || r.error && /context length|too long|context window/i.test(r.body ?? "")) tooLong++; // the model's own limit, not a fault of the run
		else if (r.error) { failed++; if (failed <= 5) console.log(model, j.id, j.arm, r.error, r.body ?? ""); }
	};
	for (const j of left(pilot)) await one(j);
	const cur = () => `${sent} sent, ${failed} failed, ${tooLong} too long for the model, ${tokens} input tokens, ${eur.toFixed(4)} reported cost`;
	console.log(`${model} first tries: ${cur()}`);
	if (failed + tooLong >= 3) return console.log(`${model}: stopped after the first tries`);
	if (tokens && !eur) console.log(`${model}: the gateway reports no cost (right for a model on your own machine), so the cap can't work`);
	const queue = left(jobs);
	// tokens are about characters / 3.6; refuse before spending if the whole run would pass the cap
	const rest = queue.reduce((s, j) => s + size(j), 0) / 3.6;
	if (tokens && (eur / tokens) * rest + eur > cap && !process.argv.includes("--sample")) return console.log(`${model}: the whole run would cost about ${((eur / tokens) * rest + eur).toFixed(2)}, above ${cap}: stopped`);
	await Promise.all(Array.from({ length: parallel }, async () => {
		while (queue.length && !stop) {
			if (eur >= cap) stop = "cost cap reached";
			else if (failed >= 15) stop = "too many failures";
			else await one(queue.shift());
		}
	}));
	console.log(`${model} done: ${cur()}${stop ? `; ${stop}, ${queue.length} left` : ""}`);
}
for (const m of models) await run(m);

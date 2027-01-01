#!/usr/bin/env node
// Sends the prepared requests to POST <base-url>/v1/decisions and writes the raw answers.
// Node 20+, no packages. Resumes: run it again with the same --out to send only what is missing.
//   node run.mjs --base-url URL --model ID --token-file FILE --out answers.jsonl [--rps 4] [--workers 6] [--limit N] [--dry]
import { appendFileSync, existsSync, readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";

const arg = (name, fallback) => {
	const i = process.argv.indexOf(`--${name}`);
	return i < 0 ? fallback : process.argv[i + 1];
};
const requests = gunzipSync(readFileSync(new URL(`./${arg("requests", "requests.jsonl.gz")}`, import.meta.url)))
	.toString("utf8").trim().split("\n").map((l) => JSON.parse(l));
let jobs = requests.flatMap((r) => Array.from({ length: r.repeat }, (_, run) => ({ ...r, run })));
const key = (j) => `${j.id}|${j.arm}|${j.run}`;
const out = arg("out", "answers.jsonl");
if (existsSync(out)) {
	const done = new Set(readFileSync(out, "utf8").split("\n").filter(Boolean)
		.map((l) => JSON.parse(l)).filter((a) => a.answers).map(key));
	jobs = jobs.filter((j) => !done.has(key(j)));
}
jobs = jobs.slice(0, Number(arg("limit", jobs.length)));
console.log(`${jobs.length} calls to send`);
if (process.argv.includes("--dry") || !jobs.length) process.exit(0);

const url = `${arg("base-url").trim().replace(/\/+$/, "").replace(/\/v1$/, "")}/v1/decisions`;
const token = readFileSync(arg("token-file"), "utf8").trim();
let model = arg("model");
if (model.startsWith("find:")) {
	// the one model the gateway lists whose id holds this word
	const res = await fetch(url.replace(/decisions$/, "models"), { headers: { authorization: `Bearer ${token}` } });
	const ids = res.ok ? (await res.json()).data.map((m) => m.id).filter((id) => id.toLowerCase().includes(model.slice(5))) : [];
	if (ids.length !== 1) { console.log(`HTTP ${res.status}; models found for ${model}: ${ids.join(", ") || "none"}. Give --model ID.`); process.exit(1); }
	model = ids[0];
}
console.log(`model ${model}`);
const gap = 1000 / Number(arg("rps", 4));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let slot = 0, next = 0, failed = 0, sent = 0, tokens = 0;

async function call(job) {
	for (let attempt = 1; ; attempt++) {
		const now = Date.now();
		const at = Math.max(now, slot);
		slot = at + gap;
		await sleep(at - now);
		const start = Date.now();
		try {
			const res = await fetch(url, {
				method: "POST",
				headers: { "content-type": "application/json", authorization: `Bearer ${token}` },
				body: JSON.stringify({ model, input: job.input, questions: job.questions }),
				signal: AbortSignal.timeout(60_000),
			});
			const text = await res.text();
			if ((res.status === 429 || res.status >= 500) && attempt < 6) {
				slot = Math.max(slot, Date.now() + 1000 * 2 ** attempt);
				continue;
			}
			if (!res.ok) return { error: `HTTP ${res.status}`, body: text.split(token).join("[redacted]").slice(0, 300) };
			const body = JSON.parse(text);
			return { answers: body.answers, usage: body.usage, ms: Date.now() - start };
		} catch (err) {
			if (attempt < 3) continue;
			return { error: String(err?.message ?? err).split(token).join("[redacted]") };
		}
	}
}
async function worker() {
	while (next < jobs.length) {
		const job = jobs[next++];
		const r = await call(job);
		appendFileSync(out, JSON.stringify({ id: job.id, arm: job.arm, run: job.run, ...r }) + "\n");
		sent++;
		tokens += r.usage?.input_tokens ?? r.usage?.prompt_tokens ?? 0;
		if (r.error) { failed++; console.log(key(job), r.error, r.body ?? ""); }
		if (failed >= 20 && failed === sent) { console.log("every call failed: stopping"); process.exit(1); }
		if (sent % 200 === 0) console.log(`${sent}/${jobs.length}, ${failed} failed, ${tokens} input tokens`);
	}
}
await Promise.all(Array.from({ length: Number(arg("workers", 6)) }, worker));
console.log(`done: ${sent} sent, ${failed} failed, ${tokens} input tokens; answers in ${out}`);

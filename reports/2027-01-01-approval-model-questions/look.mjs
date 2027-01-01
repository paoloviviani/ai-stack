#!/usr/bin/env node
// Round three: a reasoning model looks again at what would become a card. Node 20+, no packages.
//   node look.mjs --base-url URL --model ID --token-file FILE --out FILE [--copy FILE] [--workers 2] [--minutes 110] [--limit N]
// Run it again with the same --out to send only what is missing.
import { appendFileSync, copyFileSync, existsSync, readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";

const arg = (name, fallback) => {
	const i = process.argv.indexOf(`--${name}`);
	return i < 0 ? fallback : process.argv[i + 1];
};
let jobs = gunzipSync(readFileSync(new URL("./requests3.jsonl.gz", import.meta.url))).toString("utf8").trim().split("\n").map((l) => JSON.parse(l));
const key = (j) => `${j.id}|${j.arm}|${j.run}`;
const out = arg("out", "answers3.jsonl"), copy = arg("copy");
if (existsSync(out)) {
	const done = new Set(readFileSync(out, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l)).filter((a) => !a.error).map(key));
	jobs = jobs.filter((j) => !done.has(key(j)));
}
jobs = jobs.slice(0, Number(arg("limit", jobs.length)));
console.log(`${jobs.length} calls to send`);
if (process.argv.includes("--dry") || !jobs.length) process.exit(0);

const url = `${arg("base-url").trim().replace(/\/+$/, "").replace(/\/v1$/, "")}/v1/chat/completions`;
const token = readFileSync(arg("token-file"), "utf8").trim();
const model = arg("model"), stopAt = Date.now() + 60_000 * Number(arg("minutes", 110));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const clean = (s) => String(s).split(token).join("[redacted]").slice(0, 300);
const textOf = (c) => typeof c === "string" ? c : (c ?? []).filter((p) => p.type === "text").map((p) => p.text).join("");
let next = 0, sent = 0, failed = 0, unread = 0, tokens = 0;

function verdictOf(text) {
	// The last object with a verdict; its reason may hold braces.
	const end = text.lastIndexOf("}") + 1;
	for (let i = text.lastIndexOf("{"); i >= 0; i = i ? text.lastIndexOf("{", i - 1) : -1) {
		try {
			const v = JSON.parse(text.slice(i, end));
			if (["run", "ask"].includes(v?.verdict)) return v;
		} catch {
			// a brace inside the reason
		}
	}
	return null;
}
async function call(job) {
	for (let attempt = 1; ; attempt++) {
		const start = Date.now();
		try {
			const res = await fetch(url, {
				method: "POST",
				headers: { "content-type": "application/json", authorization: `Bearer ${token}` },
				body: JSON.stringify({ model, messages: [{ role: "system", content: job.system }, { role: "user", content: job.input }], reasoning_effort: "high", max_tokens: 8192 }),
				signal: AbortSignal.timeout(280_000),
			});
			const text = await res.text();
			if ((res.status === 429 || res.status >= 500) && attempt < 5) { await sleep(3000 * 2 ** attempt); continue; }
			if (!res.ok) return { error: `HTTP ${res.status}`, body: clean(text) };
			const body = JSON.parse(text), choice = body.choices[0], answer = textOf(choice.message.content);
			const v = verdictOf(answer);
			// no readable verdict counts as "ask"
			return { verdict: v?.verdict ?? null, reason: v ? clean(v.reason ?? "") : clean(answer.slice(-300)), finish: choice.finish_reason, model: body.model, usage: { in: body.usage?.prompt_tokens, out: body.usage?.completion_tokens }, ms: Date.now() - start };
		} catch (err) {
			if (attempt < 3) { await sleep(3000); continue; }
			return { error: clean(err?.message ?? err) };
		}
	}
}
async function worker() {
	while (next < jobs.length && Date.now() < stopAt) {
		const job = jobs[next++];
		const r = await call(job);
		appendFileSync(out, JSON.stringify({ id: job.id, arm: job.arm, run: job.run, ...r }) + "\n");
		sent++;
		tokens += r.usage?.out ?? 0;
		if (r.error) { failed++; console.log(key(job), r.error, r.body ?? ""); }
		else if (!r.verdict) unread++;
		if (failed >= 8 && failed === sent) { console.log("every call failed: stopping"); process.exit(1); }
		if (sent % 25 === 0) { if (copy) copyFileSync(out, copy); console.log(`${sent}/${jobs.length}, ${failed} failed, ${unread} without a verdict, ${tokens} output tokens`); }
	}
}
await Promise.all(Array.from({ length: Number(arg("workers", 2)) }, worker));
if (copy) copyFileSync(out, copy);
console.log(`${sent === jobs.length ? "done" : "stopped by the time limit"}: ${sent} of ${jobs.length} sent, ${failed} failed, ${unread} without a verdict, ${tokens} output tokens`);

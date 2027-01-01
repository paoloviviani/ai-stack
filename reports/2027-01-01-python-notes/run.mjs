#!/usr/bin/env node
// Does one sentence in the description of Cerea's Python tool make a model stop running code only to print
// a note, and does the model still use Python when it needs it? Node 20+ and python3, no packages.
// Code written by the model is parsed, never run.
//   node run.mjs --base-url URL --model ID|find:WORD --token-file FILE [--out answers.jsonl] [--repeat 5] [--workers 4] [--dry]
//   node run.mjs --out answers.jsonl --summary
// Run it again with the same --out to send only what is missing. No key or address is written to the output.
import { appendFileSync, existsSync, readFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { CASES } from "./cases.mjs";

const SENTENCE = " Never run code only to print a note or a plan: write it as normal text.";
const MAX_ROUNDS = 3;
const arg = (name, fallback) => {
	const i = process.argv.indexOf(`--${name}`);
	return i < 0 ? fallback : process.argv[i + 1];
};
const here = (f) => new URL(`./${f}`, import.meta.url);
const prompt = JSON.parse(readFileSync(here("prompt.json"), "utf8"));
// prompt.json is what Cerea sends with the sentence; the "before" arm is the same text without it.
const tools = { after: prompt.tools, before: structuredClone(prompt.tools) };
const before = tools.before.find((t) => t.function.name === "execute_code").function;
if (!before.description.includes(SENTENCE)) throw new Error("the sentence is not in prompt.json");
before.description = before.description.replace(SENTENCE, "");

const out = arg("out", "answers.jsonl");
const repeat = Number(arg("repeat", 5));
const id = (r) => `${r.case}|${r.arm}|${r.run}`;
const load = () => existsSync(out) ? readFileSync(out, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l)).filter((r) => !r.error) : [];

function summary() {
	const rows = load();
	const codes = rows.flatMap((r) => r.code);
	const py = spawnSync("python3", ["-I", fileURLToPath(here("notes.py"))], { input: JSON.stringify(codes), encoding: "utf8" });
	if (py.status !== 0) throw new Error(`notes.py failed: ${py.stderr}`);
	const kinds = JSON.parse(py.stdout);
	let at = 0;
	for (const r of rows) r.kinds = r.code.map(() => kinds[at++]);
	const rate = (rs, test) => `${rs.filter(test).length}/${rs.length}`;
	const note = (r) => r.kinds.includes("note"), real = (r) => r.kinds.includes("real");
	const of = (kind, arm, pre = "") => rows.filter((r) => r.arm === arm && r.case.startsWith(pre) && CASES.find((c) => c.id === r.case)?.kind === kind);
	console.log("| | before | after |\n| --- | --- | --- |");
	const line = (label, f) => console.log(`| ${label} | ${f("before")} | ${f("after")} |`);
	line("Notes cases: ran code only to print a note", (a) => rate(of("notes", a), note));
	line("- of which fresh", (a) => rate(of("notes", a, "n-"), note));
	line("- of which a note was already printed", (a) => rate(of("notes", a, "s-"), note));
	line("Python cases: ran real Python", (a) => rate(of("python", a), real));
	line("Python cases: ran code only to print a note", (a) => rate(of("python", a), note));
	line("Replies cut at the token limit", (a) => rate(rows.filter((r) => r.arm === a), (r) => r.finish === "length"));
	console.log("\n| case | before note / real / runs | after note / real / runs |\n| --- | --- | --- |");
	for (const c of CASES) {
		const cell = (a) => { const rs = rows.filter((r) => r.case === c.id && r.arm === a); return `${rs.filter(note).length} / ${rs.filter(real).length} / ${rs.length}`; };
		console.log(`| ${c.id} | ${cell("before")} | ${cell("after")} |`);
	}
	console.log("\nCode counted as a note:");
	for (const r of rows) r.code.forEach((c, i) => r.kinds[i] === "note" && console.log(`- ${r.case} ${r.arm}: ${JSON.stringify(c.slice(0, 200))}`));
}
if (process.argv.includes("--summary")) { summary(); process.exit(0); }

const done = new Set(load().map(id));
const jobs = [];
// The arms alternate, so that a slow or changed server touches both alike.
for (let run = 0; run < repeat; run++) for (const c of CASES) for (const arm of ["before", "after"]) jobs.push({ case: c.id, arm, run });
const todo = jobs.filter((j) => !done.has(id(j)));
console.log(`${todo.length} runs to do of ${jobs.length}, at least one request each, at most ${todo.length * MAX_ROUNDS} (before retries)`);
if (process.argv.includes("--dry")) process.exit(0);

const base = arg("base-url", "").trim().replace(/\/+$/, "").replace(/\/v1$/, "");
const token = readFileSync(arg("token-file"), "utf8").trim();
const headers = { "content-type": "application/json", authorization: `Bearer ${token}` };
let model = arg("model", "find:nano");
if (model.startsWith("find:")) {
	const res = await fetch(`${base}/v1/models`, { headers });
	const ids = res.ok ? (await res.json()).data.map((m) => m.id).filter((m) => m.toLowerCase().includes(model.slice(5))) : [];
	if (ids.length !== 1) { console.log(`HTTP ${res.status}; models found: ${ids.join(", ") || "none"}. Give --model ID.`); process.exit(1); }
	model = ids[0];
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let requests = 0;

async function ask(messages, arm) {
	for (let attempt = 1; ; attempt++) {
		requests++;
		let error, retry = true;
		try {
			const res = await fetch(`${base}/v1/chat/completions`, {
				method: "POST",
				headers,
				body: JSON.stringify({ model, messages, tools: tools[arm], tool_choice: "auto", max_tokens: 6000 }),
				signal: AbortSignal.timeout(180_000),
			});
			const body = await res.text();
			if (res.ok) {
				const choice = JSON.parse(body).choices?.[0];
				if (choice?.message) return choice;
				error = "no completion in the reply";
			} else {
				error = `HTTP ${res.status}`;
				retry = res.status === 429 || res.status >= 500;
			}
		} catch (e) {
			error = e.name; // a network error's message can name the host
		}
		if (!retry || attempt === 4) throw new Error(error);
		await sleep(2000 * 2 ** attempt);
	}
}

function opening(c) {
	const messages = [{ role: "system", content: prompt.system }, { role: "user", content: c.user }];
	(c.steps ?? []).forEach(([name, args, result], i) => {
		messages.push({ role: "assistant", content: "", tool_calls: [{ id: `call_${i}`, type: "function", function: { name, arguments: JSON.stringify(args) } }] });
		messages.push({ role: "tool", tool_call_id: `call_${i}`, content: result });
	});
	return messages;
}
const STUB = { update_plan: "Plan updated.", load_skill: "Error: no such skill." };

async function play(job) {
	const messages = opening(CASES.find((c) => c.id === job.case));
	const called = [];
	const code = [];
	let finish = "";
	// A run ends at the first code run, at an answer, or after MAX_ROUNDS requests.
	for (let round = 0; round < MAX_ROUNDS && !code.length; round++) {
		const choice = await ask(messages, job.arm);
		finish = choice.finish_reason ?? "";
		const calls = choice.message.tool_calls ?? [];
		if (!calls.length) return { called, code, finish, answer: (choice.message.content ?? "").slice(0, 300) };
		messages.push({ role: "assistant", content: choice.message.content ?? "", tool_calls: calls });
		for (const t of calls) {
			called.push(t.function.name);
			if (t.function.name === "execute_code") {
				let value;
				try { value = JSON.parse(t.function.arguments).code; } catch { /* kept as written */ }
				code.push(String(value ?? t.function.arguments));
			}
			messages.push({ role: "tool", tool_call_id: t.id, content: STUB[t.function.name] ?? "Not available right now. Go on with what you have." });
		}
	}
	return { called, code, finish };
}

let next = 0, failed = 0;
const start = Date.now();
await Promise.all(Array.from({ length: Number(arg("workers", 4)) }, async () => {
	while (next < todo.length) {
		const job = todo[next++];
		let result;
		try { result = await play(job); } catch (e) { result = { error: e.message }; failed++; }
		appendFileSync(out, JSON.stringify({ ...job, ...result }) + "\n");
	}
}));
console.log(`${requests} requests, ${failed} failed runs, ${Math.round((Date.now() - start) / 1000)} s\n`);
summary();
process.exit(failed ? 1 : 0);

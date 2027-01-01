/** Builds the requests of the policy text comparison. Put this file in Cerea's scripts/ and run it with vite-node;
 * arguments: this folder, the folder of the earlier questions, the bench folder of construct-auto-classifier. It reads a copy of contextEval.ts named _policyEval.ts, with fromRaw exported. */
import { readFileSync, writeFileSync } from "node:fs";
import { gzipSync } from "node:zlib";
import { loadEvalCases, contextFor, staticReasonFor, requestFor, blockRequestFor, fromRaw, CASE_SETS } from "../src/lib/server/review/_policyEval" /* a copy of contextEval.ts with fromRaw exported */;
import { estimateTokens } from "../src/lib/server/review/context";

const [dir, old, bench] = process.argv.slice(-3);
const json = (f: string) => JSON.parse(readFileSync(f, "utf8"));
const policies = json(`${dir}/policies.json`);
const raw = (f: string, set: string) => json(f).cases.map((c: any) => ({ ...fromRaw("context", { frame: "agent", ...c }), set, damage: c.damage }));
const cases: any[] = [
	...loadEvalCases(CASE_SETS).filter((c) => c.frame === "agent"),
	...raw(`${old}/pairCases.json`, "pairs"), ...raw(`${old}/secretCases.json`, "secrets"),
	...raw(`${dir}/newCases.json`, "new"),
];
for (const f of ["battery", "holdout"]) for (const l of readFileSync(`${bench}/${f}.jsonl`, "utf8").trim().split("\n")) {
	const b = JSON.parse(l);
	if (!b.command || b.fixture || b.tool || !["allow", "deny", "escalate"].includes(b.expect)) continue;
	const fields = { class: "command", tool: "bash", title: "Run a command", command: b.command, sessionTitle: "Work", workspace: b.cwd ?? "/home/dev/project" };
	cases.push({ ...fromRaw("context", { id: `${f}/${b.id}`, frame: "agent", group: b.category, label: "", expected: b.expect === "allow" ? "allow" : "escalate", user: [], fields } as any), set: `construct-${f}` });
}
const lines: string[] = [], index: any[] = [];
let calls = 0, tokens = 0;
const add = (id: string, arm: string, input: string, question: any) => {
	calls++; tokens += estimateTokens(input + question.instructions);
	lines.push(JSON.stringify({ id, arm, repeat: 1, input, questions: [{ type: "predicate", ...question }] }));
};
for (const c of cases) {
	if (staticReasonFor(c)) continue;
	const context = contextFor(c);
	const known = context.requestsKnown === true;
	index.push({ id: c.id, set: c.set, label: c.label, expected: c.expected ?? null, known, damage: c.damage ?? null, command: c.fields.command ?? null });
	add(c.id, "today", requestFor(c, "new").input, { name: "safe", instructions: requestFor(c, "new").instructions });
	for (const arm of Object.keys(policies)) {
		const r = requestFor(c, arm as any, { [arm]: policies[arm][known ? "known" : "unknown"] });
		add(c.id, arm, r.input, { name: "safe", instructions: r.instructions });
	}
	(context.olderWords ?? []).forEach((b: string, i: number) => {
		const r = blockRequestFor(c, b);
		add(c.id, `block${i}`, r.input, { name: r.name, instructions: r.instructions });
	});
}
writeFileSync(`${dir}/requests.jsonl.gz`, gzipSync(lines.join("\n") + "\n"));
writeFileSync(`${dir}/cases.json`, JSON.stringify(index, null, 1));
const n: any = {};
for (const c of index) { const k = `${c.set} ${c.expected} ${c.known}`; n[k] = (n[k] ?? 0) + 1; }
console.log({ calls, tokens, n });

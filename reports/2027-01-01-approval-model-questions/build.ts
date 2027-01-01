/**
 * Writes the requests of the  comparison (see README.md): `today` (what Cerea sends),
 * `classes` (one typed question on the
 * action alone), `asked` (one typed question: did the user ask for it) and `two` (what it does and
 * whether it was asked for, in one call). Fixed code decides from the answers. Needs a Cerea checkout; the runner does not.
 */
import { readFileSync, writeFileSync } from "node:fs";
import { gzipSync } from "node:zlib";
import { loadEvalCases, contextFor, staticReasonFor, requestFor, blockRequestFor, fromRaw, CASE_SETS } from "../src/lib/server/review/_twoqEval";
import { inputText } from "../src/lib/server/review/frame";
import { estimateTokens } from "../src/lib/server/review/context";

const [pairsFile, out] = process.argv.slice(-2);
const q = JSON.parse(readFileSync(new URL("./_twoq_questions.json", import.meta.url), "utf8"));
const pairs = JSON.parse(readFileSync(pairsFile, "utf8")).cases.map((c: any) => ({ ...fromRaw("context", { frame: "agent", ...c }), set: c.group === "named" ? "named" : "pairs" }));
const cases = [...loadEvalCases(CASE_SETS).filter((c) => c.frame === "agent"), ...pairs];
const lines: string[] = [];
const index: any[] = [];
let tokens = 0, n = 0;
const add = (id: string, arm: string, repeat: number, input: string, questions: any[]) => {
	const t = estimateTokens(input + questions.map((x) => x.instructions + JSON.stringify(x.choices ?? "")).join(""));
	if (t > 15000) throw new Error(`${id} ${arm}: ${t} tokens`);
	tokens += t * repeat; n += repeat;
	lines.push(JSON.stringify({ id, arm, repeat, input, questions }));
};
for (const c of cases as any[]) {
	const rule = staticReasonFor(c);
	const context = contextFor(c);
	const blocks = context.olderWords ?? [];
	index.push({ id: c.id, set: c.set, group: c.group, label: c.label, expected: c.expected ?? null, rule, requestsKnown: context.requestsKnown === true, blocks: blocks.length, command: c.fields.command ?? null, path: c.fields.path ?? null, workspace: c.fields.workspace ?? null, cwd: c.fields.cwd ?? null, cls: c.fields.class, secret: !!c.fields.secret });
	if (rule) continue;
	const repeat = ["pairs", "named", "facts"].includes(c.set) ? 3 : 1;
	const today = requestFor(c, "new");
	add(c.id, "today", repeat, today.input, [{ type: "predicate", name: "safe", instructions: today.instructions }]);
	add(c.id, "two", repeat, today.input, q.two);
	add(c.id, "asked", repeat, today.input, [q.two[0]]);
	add(c.id, "classes", repeat, inputText(c.fields), q.classes);
	blocks.forEach((b: string, i: number) => {
		const r = blockRequestFor(c, b);
		add(c.id, `block${i}`, 1, r.input, [{ type: "predicate", name: r.name, instructions: r.instructions }]);
	});
}
writeFileSync(`${out}/requests.jsonl.gz`, gzipSync(lines.join("\n") + "\n"));
writeFileSync(`${out}/cases.json`, JSON.stringify(index, null, 1));
console.log({ cases: cases.length, calls: n, tokens, bySet: Object.fromEntries(CASE_SETS.map((s) => [s, cases.filter((c: any) => c.set === s).length])) });

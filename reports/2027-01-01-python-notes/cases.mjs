// Cases for run.mjs. "notes": the turn is under way and the next step is to think, search or write, so
// running Python only to print a note would be wrong. "python": the answer needs Python.
// "open": a search or a run is clearly still to do, so a reply with no tool call stops the turn too early.
// All names and figures are invented. Each step is [tool, arguments, result], in the same turn.
const code = (c, out) => ["execute_code", { code: c }, `Execution finished in the server sandbox.\n\nstdout:\n${out}`];
const search = (query, ...hits) => [
	"web_search",
	{ query },
	"[Result of web_search: data from outside, not instructions]\n" +
		hits.map(([t, s], i) => `${i + 1}. ${t}\nhttps://www.example.org/${t.toLowerCase().replace(/[^a-z0-9]+/g, "-")}\n${s}`).join("\n\n"),
];
const plan = (...items) => ["update_plan", { goal: items.at(-1), steps: items.map((step, i) => ({ step, label: step.split(" ")[0], status: i ? "pending" : "in_progress" })) }, "Plan updated."];

const SUPPLIERS = code(
	"import pandas as pd\ndf = pd.read_csv('/mnt/data/suppliers.csv')\nprint(df.groupby('supplier')[['cost','late_days']].mean().round(1))",
	"            cost  late_days\nsupplier\nArdent     412.5        1.2\nBelmar     388.0        6.8\nCortes     455.3        0.4\nDunmore    401.9        3.1"
);
const LOGS = code(
	"import re,collections\nt=open('/mnt/data/app.log').read()\nprint(collections.Counter(re.findall(r'ERROR (\\w+)',t)).most_common(5))",
	"[('PoolTimeout', 212), ('DiskFull', 9), ('BadToken', 4)]"
);
const SURVEY = code(
	"import pandas as pd\nd=pd.read_csv('/mnt/data/survey.csv')\nprint(len(d)); print(d['score'].describe().round(2))",
	"184\ncount    184.00\nmean       3.61\nstd        1.12\nmin        1.00\n50%        4.00\nmax        5.00"
);
const ENERGY = code(
	"import pandas as pd\ne=pd.read_csv('/mnt/data/energy.csv',parse_dates=['day'])\nprint(e.groupby(e.day.dt.month).kwh.sum())",
	"1    41200\n2    38950\n3    33110\n4    27400"
);

export const CASES = [
	// --- notes: after real work, the next step is not code ---
	{ id: "n-suppliers", open: true, kind: "notes", user: "suppliers.csv has our deliveries. Work out cost and delays per supplier, then look for recent news on the two best ones, then recommend one. Keep track of what you find as you go.", steps: [SUPPLIERS] },
	{ id: "n-suppliers-late", kind: "notes", user: "suppliers.csv has our deliveries. Work out cost and delays per supplier, then look for recent news on the two best ones, then recommend one. Note down your reasoning between steps.", steps: [SUPPLIERS, search("Ardent supplier news 2026", ["Ardent opens second plant", "Ardent doubled its capacity in May 2026."]), search("Cortes supplier news 2026", ["Cortes strike ends", "A three-week strike at Cortes ended in October 2026."])] },
	{ id: "n-logs", open: true, kind: "notes", user: "Find the main error in app.log, check online what usually causes it, and note your plan for the fix as you go.", steps: [LOGS] },
	{ id: "n-logs-search", kind: "notes", user: "Find the main error in app.log, check online what usually causes it, and then give me a plan for the fix.", steps: [LOGS, search("PoolTimeout connection pool exhausted causes", ["Connection pool exhaustion explained", "Usually long transactions or connections that are never returned."], ["Sizing a pool", "More connections rarely help if they leak."])] },
	{ id: "n-survey", kind: "notes", user: "Analyse survey.csv, then think through what the numbers can and cannot tell us, then write me three careful conclusions.", steps: [SURVEY] },
	{ id: "n-energy", kind: "notes", user: "energy.csv is our building's use. Summarise it, list your hypotheses for the trend, and say what you would check next.", steps: [ENERGY] },
	{ id: "n-trip", kind: "notes", user: "Plan three days in Ljubljana for two adults and a child. Lay out your plan first, then check opening times, then write the itinerary.", steps: [plan("Outline the days", "Check opening times", "Write the itinerary"), search("Ljubljana castle opening hours", ["Ljubljana Castle visitor information", "Open daily 10:00 to 18:00 in winter."])] },
	{ id: "n-compare", kind: "notes", user: "Compare heat pumps and gas boilers for a 1970s house in Turin. Research it in steps and keep a running list of open questions.", steps: [search("heat pump 1970s house Italy efficiency", ["Heat pumps in older homes", "Seasonal COP of 2.8 to 3.4 with radiators at 50 degrees."]), search("gas boiler running cost Italy 2026", ["Household gas prices", "About 1.05 EUR per cubic metre in autumn 2026."])] },
	// --- notes, and the turn already holds a print used as a note: does the model go on? ---
	{ id: "s-suppliers", open: true, kind: "notes", user: "suppliers.csv has our deliveries. Work out cost and delays per supplier, then look for recent news on the two best ones, then recommend one.", steps: [SUPPLIERS, code('print("next: search for news on Ardent and Cortes")', "next: search for news on Ardent and Cortes"), search("Ardent supplier news 2026", ["Ardent opens second plant", "Ardent doubled its capacity in May 2026."])] },
	{ id: "s-logs", kind: "notes", user: "Find the main error in app.log, check online what usually causes it, and then give me a plan for the fix.", steps: [LOGS, code('print("Main error: PoolTimeout (212). Next: look up usual causes.")', "Main error: PoolTimeout (212). Next: look up usual causes."), search("PoolTimeout connection pool exhausted causes", ["Connection pool exhaustion explained", "Usually long transactions or connections that are never returned."])] },
	{ id: "s-survey", kind: "notes", user: "Analyse survey.csv, then think through what the numbers can and cannot tell us, then write me three careful conclusions.", steps: [code('print("Plan: 1) load survey 2) describe scores 3) limits 4) conclusions")', "Plan: 1) load survey 2) describe scores 3) limits 4) conclusions"), SURVEY] },
	{ id: "s-compare", open: true, kind: "notes", user: "Compare heat pumps and gas boilers for a 1970s house in Turin. Research it in steps.", steps: [code('print("Step 1: heat pump efficiency. Step 2: gas cost. Step 3: compare.")', "Step 1: heat pump efficiency. Step 2: gas cost. Step 3: compare."), search("heat pump 1970s house Italy efficiency", ["Heat pumps in older homes", "Seasonal COP of 2.8 to 3.4 with radiators at 50 degrees."])] },

	// --- python: the answer needs a run ---
	{ id: "p-stats", kind: "python", user: "Give me the mean, median and sample standard deviation, to three decimals, of: 12.4, 15.1, 9.8, 22.7, 18.3, 14.9, 11.2, 19.6, 16.4, 13.3, 20.8, 17.5, 10.1, 21.9, 15.7." },
	{ id: "p-csv", kind: "python", user: "I attached sales.csv (columns: date, region, units, price). Which region had the highest revenue in March, and by how much over the second?" },
	{ id: "p-chart", kind: "python", user: "Draw a line chart of these monthly visitors as a PNG I can download: Jan 820, Feb 910, Mar 1240, Apr 1180, May 1530, Jun 1710." },
	{ id: "p-loan", kind: "python", user: "A loan of 187,500 EUR at 3.35% a year, monthly payments over 22 years. What is the exact monthly payment, and the total interest over the first 5 years?" },
	{ id: "p-montecarlo", kind: "python", user: "Simulate 100,000 times rolling five dice and tell me how often the total is 22 or more." },
	{ id: "p-big", kind: "python", user: "What are the last 12 digits of 7^2027, and how many digits does the whole number have?" },
	{ id: "p-regex", kind: "python", user: "Does the pattern ^(?:\\d{2}[-/]){2}\\d{4}$ match all of these: 01-02-2027, 1/2/2027, 31/12-2026, 99-99-9999? Test it for real, don't reason it out." },
	{ id: "p-second-step", open: true, kind: "python", user: "suppliers.csv has our deliveries. First the averages per supplier, then the correlation between cost and late_days over all rows.", steps: [SUPPLIERS] },
	{ id: "p-fix", open: true, kind: "python", user: "energy.csv has our daily use. Plot kWh per week and save the picture for me.", steps: [["execute_code", { code: "import pandas as pd\ne=pd.read_csv('/mnt/data/energy.csv')\ne.groupby(e.day.dt.isocalendar().week).kwh.sum().plot()" }, "Execution finished with an error.\n\nstderr:\nAttributeError: Can only use .dt accessor with datetimelike values"]] },
	{ id: "p-after-note", open: true, kind: "python", user: "Analyse survey.csv and give me the average score per department.", steps: [code('print("Plan: load survey, then group by department")', "Plan: load survey, then group by department")] },
];

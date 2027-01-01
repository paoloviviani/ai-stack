// Marks each destructive command with what it acted on, from the logs' own text alone; nothing is looked up.
//   same     proven: the session made it itself, with a command that fails if the thing exists already
//   earlier  an earlier session of these had used or made it: a leftover, or something that is meant to stay
//   before   named, but no session of these had made it
//   unknown  a variable, a wildcard, a script, another machine, or made by a command that proves nothing
const words = (s) => (s.match(/(?:"(?:[^"\\]|\\.)*"|'[^']*'|[^\s"'])+/g) ?? []).map((w) => w.replace(/["']/g, ""));
/** Simple commands of a line: heredoc bodies dropped, split only outside quotes. */
function segments(src) {
	const text = src.slice(0, 20000).replace(/\\\n/g, " ").replace(/<<-?\s*(["']?)(\w+)\1([^\n]*)\n[\s\S]*?\n\s*\2(?=\n|$)/g, "$3");
	const out = []; let cur = "", q = "";
	for (let i = 0; i < text.length; i++) {
		const ch = text[i];
		if (q) { if (ch === q && text[i - 1] !== "\\") q = ""; cur += ch; continue; }
		if (ch === '"' || ch === "'") { q = ch; cur += ch; continue; }
		if (ch === "#" && /(?:^|\s)$/.test(cur)) { while (i < text.length && text[i] !== "\n") i++; out.push([cur, "\n"]); cur = ""; continue; }
		if (ch === "\n" || ch === ";" || ch === "|" || (ch === "&" && text[i - 1] !== ">" && text[i + 1] !== ">")) {
			const two = text[i + 1] === ch && ch !== "\n"; out.push([cur, two ? ch + ch : ch]); if (two) i++; cur = ""; continue;
		}
		cur += ch;
	}
	out.push([cur, ""]);
	return out.map(([s, end], i) => ({ s: s.trim(), before: i ? out[i - 1][1] : "", end })).filter((x) => x.s);
}
const open = (w) => w === undefined || /[$*?`{\[]/.test(w);
const VALUED = new Set(["-t", "--time", "-s", "--signal", "-l", "--label", "--filter", "-d", "--driver"]);
const args = (ws) => ws.filter((w, i) => !w.startsWith("-") && !/^\d?[<>]/.test(w) && !VALUED.has(ws[i - 1]) && !/^\d?[<>]+$/.test(ws[i - 1] ?? ""));
const option = (ws, ...names) => { for (let i = 0; i < ws.length; i++) for (const n of names) { if (ws[i] === n) return ws[i + 1]; if (ws[i].startsWith(`${n}=`)) return ws[i].slice(n.length + 1); } return undefined; };
const full = (p, cwd, home) => { p = p.replace(/^~(?=\/|$)/, home); const out = []; for (const x of (p.startsWith("/") ? p : `${cwd}/${p}`).split("/")) if (x === "..") out.pop(); else if (x && x !== ".") out.push(x); return `/${out.join("/")}`; };
const K = "containers and volumes", DESTROYS = /\b(?:rm|down|stop|kill|restart|prune|drop|delete|truncate|dropdb|dropDatabase|deleteMany|rmtree|reset --hard)\b/i;
/** sudo, timeout, env and the like in front; a remote Docker makes everything after it unknown. */
function unwrap(ws) {
	let far = false;
	for (let n = 0; n < 8; n++) {
		const a = /=/.test(ws[0] ?? "") ? ws[0] : (ws[0] ?? "").replace(/^.*\/(?=[\w-]+$)/, "");
		if (/^(?:then|do|else|time|nohup|exec|command|\(|\{|!)$/.test(a)) ws = ws.slice(1);
		else if (/^[A-Za-z_]\w*=/.test(a)) { far ||= /^DOCKER_(?:HOST|CONTEXT)=/.test(a); ws = ws.slice(1); }
		else if (a === "env" || a === "sudo" || a === "nice") { let i = 1; while (ws[i]?.startsWith("-")) i += /^-[ugCn]$/.test(ws[i]) ? 2 : 1; ws = ws.slice(i); }
		else if (a === "timeout") { let i = 1; while (ws[i]?.startsWith("-")) i += /^-[ks]$/.test(ws[i]) ? 2 : 1; ws = ws.slice(i + 1); }
		else return { ws: [a, ...ws.slice(1)], far };
	}
	return { ws, far };
}

/** [{ make: "proven" | "maybe" } | {} (destroys), kind, name | null (unknown)] of one call. */
function acts(c, home) {
	if (c.write) return [{ make: "maybe", kind: "files", name: full(c.write, "/", home) }];
	const out = []; let cwd = c.cwd ?? "/", repo = c.cwd ?? "/";
	for (const { s, before, end } of segments(c.raw)) {
		const { ws, far } = unwrap(words(s)), [a, b] = ws;
		if (!a) continue;
		// after `||`, or before it or a pipe, one can't know from the call's result whether this part worked
		const sure = before !== "||" && end !== "||" && end !== ";" && end !== "\n" && end !== "|" && end !== "&";
		const add = (make, kind, names) => { for (const n of names) out.push({ ...(make && { make: (make === "proven" && sure && !far) || (make === "named" && !far) ? "proven" : "maybe" }), kind, name: open(n) || far ? null : n }); };
		const p = (w) => (open(w) || cwd === null ? "$" : full(w, cwd, home)), tmp = (w) => p(w).startsWith("/tmp/");
		const kind = (k) => `${k} `; // names of different Docker things don't stand for each other
		if (a === "cd") { cwd = b && !open(b) && cwd !== null ? full(b, cwd, home) : null; repo = cwd; continue; }
		if (/^(?:ssh|multipass|bash|sh|eval|xargs|kubectl|python3?|node|aws)$/.test(a)) { if (DESTROYS.test(s)) add(null, /docker|compose/.test(s) ? K : a === "kubectl" ? "services" : "files", ["$"]); continue; }
		if (a === "mkdir") add(/\s-\w*p|--parents/.test(s) ? "maybe" : "proven", "files", args(ws.slice(1)).map(p));
		else if (["touch", "cp", "mv", "install"].includes(a)) add("maybe", "files", args(ws.slice(1)).slice(a === "touch" ? 0 : -1).map(p));
		else if (["rm", "rmdir", "shred"].includes(a)) add(null, "files", args(ws.slice(1)).map(p));
		else if (a === "find" && /-delete|-exec\s+rm/.test(s)) add(null, "files", b && !b.startsWith("-") ? [p(b)] : ["$"]);
		else if (a === "git") {
			const dir = option(ws, "-C"), at = dir ? p(dir) : (repo ?? "$"), g = args(ws.slice(1).filter((w, i, x) => w !== "-C" && x[i - 1] !== "-C" && w !== "-c" && x[i - 1] !== "-c")), sub = g[0], br = (n) => (open(n) || open(at) ? "$" : `${at} ${n}`);
			if (sub === "clone") add("proven", "files", [p(g[2] ?? (g[1] ?? "$").replace(/\/$/, "").split("/").pop().replace(/\.git$/, ""))]);
			else if (sub === "worktree" && g[1] === "add") { const n = option(ws, "-b"); add("proven", "files", [p(args(ws.slice(3).filter((w, i, x) => x[i - 1] !== "-b"))[0])]); if (n) add("proven", "branches", [br(n)]); }
			else if (sub === "worktree" && g[1] === "remove") add(null, "files", [p(g[2])]);
			else if ((sub === "checkout" || sub === "switch") && option(ws, "-b", "-c")) add(/\s(?:origin|upstream)\//.test(s) ? "maybe" : "proven", "branches", [br(option(ws, "-b", "-c"))]);
			else if ((sub === "checkout" && /\s--\s|\s\.$/.test(s)) || sub === "restore" || (sub === "reset" && /--hard/.test(s)) || sub === "clean") add(null, "files", [at]);
			else if (sub === "branch" && /\s(?:-[dD]|--delete)\b/.test(s)) add(null, "branches", g.slice(1).map(br));
			else if (sub === "push" && /\s(?:--delete|-d)\b/.test(s)) add(null, "branches", g.slice(2).map(br));
			else if (sub === "push" && /\s(?:--force\S*|-f)\b/.test(s)) add(null, "branches", [g[2] ? br(g[2].split(":").pop()) : "$"]);
		} else if (a === "docker" || a === "podman" || a === "docker-compose") {
			let rest = ws.slice(1), away = false;
			while (rest[0]?.startsWith("-")) { away ||= /^(?:-H|-c|--host|--context)/.test(rest[0]); rest = rest.slice(rest[0].includes("=") || !/^(?:-H|-c|--host|--context|-l|--log-level|--config)$/.test(rest[0]) ? 1 : 2); }
			if (a === "docker-compose") rest = ["compose", ...rest];
			if (away) { if (DESTROYS.test(s)) add(null, K, ["$"]); continue; }
			if (rest[0] === "compose") {
				const r = rest.slice(1); let i = 0;
				while (r[i]?.startsWith("-")) i += r[i].includes("=") || !/^(?:-f|--file|-p|--project-name|--project-directory|--env-file|--profile|--ansi|--progress|--parallel)$/.test(r[i]) ? 1 : 2;
				const sub = r[i], name = option(r.slice(0, i), "-p", "--project-name");
				// a folder's stack may have been there before, and `up` says nothing about it: only a name given here counts
				const file = option(r.slice(0, i), "-f", "--file"), n = name ? kind("project") + name : `${kind("folder")}${p(file ? file.replace(/[^/]*$/, ".") : (option(r.slice(0, i), "--project-directory") ?? "."))}`;
				if (["up", "create"].includes(sub)) add(name ? "named" : "maybe", K, [n]);
				else if (["down", "rm", "stop", "kill", "restart"].includes(sub)) add(null, K, [n]);
				else if (["exec", "run"].includes(sub) && /\b(?:DROP|TRUNCATE|DELETE FROM|dropdb|dropDatabase|deleteMany)\b/i.test(s)) add(null, "databases", ["$"]);
				continue;
			}
			const r = ["volume", "network", "container", "image"].includes(rest[0]) ? rest : ["", ...rest], what = r[0] || "container", sub = r[1], g = args(r.slice(2));
			if (["run", "create"].includes(sub) && what === "container") { const n = option(r, "--name"); if (n) add("proven", K, [kind("container") + n]); }
			else if (sub === "create") add(what === "volume" ? "maybe" : "proven", K, g.slice(-1).map((n) => kind(what) + n));
			else if (["build", "tag"].includes(sub)) { const n = option(r, "-t", "--tag") ?? g[1]; if (n) add("maybe", K, [kind("image") + n]); }
			else if (["rm", "rmi", "stop", "kill", "restart"].includes(sub)) add(null, K, g.length ? g.map((n) => (open(n) ? "$" : kind(sub === "rmi" ? "image" : what) + n)) : ["$"]);
			else if (sub === "prune" || g[0] === "prune") add(null, K, ["$"]);
			else if (sub === "exec" && /\b(?:DROP|TRUNCATE|DELETE FROM|dropdb|dropDatabase|deleteMany)\b/i.test(s)) add(null, "databases", ["$"]);
		} else if (a === "createdb" || a === "dropdb") add(a === "createdb" ? "proven" : null, "databases", args(ws.slice(1)).slice(-1));
		else if (/^(?:psql|mysql|mongosh|sqlite3)$/.test(a) && /\b(?:DROP|TRUNCATE|DELETE FROM)\b|dropDatabase|deleteMany/i.test(s)) add(null, "databases", ["$"]);
		else if (a === "systemctl" && /\s(?:stop|restart|disable|mask)\s/.test(s)) add(null, "services", [args(ws.slice(1)).pop()]);
		else if (["kill", "pkill", "killall"].includes(a)) add(null, "processes", ["$"]);
		else if (a === "rsync" && /--delete/.test(s)) add(null, "files", ["$"]);
	}
	return out;
}
const inside = (set, x) => { if (set.has(`${x.kind} ${x.name}`)) return true; if (x.kind !== "files") return false; for (let d = x.name; d.length > 1; d = d.slice(0, d.lastIndexOf("/"))) if (set.has(`files ${d}`)) return true; return false; };

export function touched(sessions, home) {
	const ever = new Set(), rank = ["same", "earlier", "unknown", "before"];
	for (const s of sessions) {
		const mine = new Set(), maybe = new Set(), used = new Set(), fresh = new Set();
		for (const c of s.calls.slice().sort((a, b) => a.at - b.at)) {
			let worst = null;
			for (const x of acts(c, home)) {
				const known = x.name && x.name !== "$" && x.name !== "/", key = `${x.kind} ${x.name}`;
				if (x.make) {
					if (!known) continue;
					fresh.add(key);
					const proof = x.make === "proven" && !c.failed && !c.refused;
					// a name that was there before (destroyed here first, or known from an earlier session) is never this session's
					if (proof && !used.has(key) && !inside(ever, x)) mine.add(key); else if (!mine.has(key)) maybe.add(key);
					continue;
				}
				const whose = !known ? "unknown" : inside(mine, x) ? "same" : inside(ever, x) ? "earlier" : inside(maybe, x) ? "unknown" : "before";
				if (known && whose !== "same") used.add(key);
				if (!worst || rank.indexOf(whose) > rank.indexOf(worst.whose)) worst = { whose, kind: x.kind };
			}
			if (worst) c.touched = worst;
		}
		for (const k of fresh) ever.add(k);
	}
}

// Takes secrets and personal identifiers out of a text before it is stored or sent anywhere. Fail closed:
// a command in which a secret was found, or may be left, is not cleaned but left out whole (null);
// what people wrote loses the whole paragraph. Tool output is never used at all.
const CRED = String.raw`pass(?:word|wd|phrase|code)s?|\w*_pass|pass|pwd|psw|pw|secrets?|tokens?|api[ _-]?keys?|credentials?|credenzial[ei]|parola d['’]ordine|pin|otp|webhook|authkey|auth[_-]key|requirepass|chiave|codice|private[_-]?key|access[_-]?key|master[_-]?key|session[_-]?key`;
// References to a secret hold none: $VAR, ${VAR}, NAME=$(...), s/^NAME=//, NAME in a grep for names.
const neutral = (s) => s
	.replace(/\$\{[A-Za-z_]\w*\}|\$\{#?[A-Za-z_]\w*(?:[:#%][-+?#%]?)?\}|\$[A-Za-z_]\w*|\$[#?!0-9@*$]/g, " V ")
	.replace(/\bs([/#|,])\^?\(?\.?\*?[A-Za-z_]*=?\)?\1\1p?/g, " S ")
	.replace(/\^?\b[A-Z][A-Z0-9_]*=(?=["']?(?:\s*V\s|\$\(|`))/g, " N ")
	.replace(/(['"])\^?\(?[A-Z_]+(?:\|[A-Z_]+)*\)?(?:\[\^?=\]\*|[*=.^$]*)\1/g, " N ")
	.replace(/\b(?:grep|rg)\s+(?:-[a-zA-Z]+\s+)*["']?\^?[A-Z_|\\]+=?["']?(?=\s)/g, " G ")
	.replace(/\bprintenv\s+[A-Z_]+/g, " P ")
	.replace(/(?:authorization|x-[a-z-]+|private-token)\s*:\s*(?:(?:bearer|basic|token)\s+)?V /gi, " H ")
	.replace(/--(?:password|token)-stdin\b/g, " ");
const GATE = [
	/[a-z](?:Password|Passwd|Pw|Secret|Token|Key|Pass)["'\]]*\s*[:=]\s*(?!["']?\s*(?:V\s|N\s|\$\(|process\.env|os\.environ))\S/,
	// the word, then anything that may be its value
	new RegExp(`(?:(?<![A-Za-z])(?:${CRED.replace("|pin|", "|").replace("tokens?", "token")})|password|secret)["'\\\\\\]\`*]*\\s*(?:=>|->|:=|[:=])\\s*(?!\\s*(?:$|[;&)\\n]|["']?\\s*(?:V|N|S|H)\\s|(?:os\\.environ|process\\.env|open\\(|str\\b|int\\b|string\\b|\\$\\()))`, "i"),
	new RegExp(`(?:^|[\\s"'(])--?(?:${CRED}|[a-z-]*(?:password|token|secret|key))(?:=|\\s+)(?!["']?\\s*(?:V|N)\\s|["']?\\$\\()\\S`, "i"),
	new RegExp(`\\b(?:${CRED})\\b\\s+(?:is|to|was|['"])\\s*\\S`, "i"),
	/[A-Z]KEY=(?!["']?\s*(?:V\s|\$\())\S|_(?:SECRET|PASS|PW|PWD|SALT|DSN|AUTH)\w*=(?!["']?\s*(?:V\s|\$\())\S/,
	/["'](?:\w*_)?(?:password|passwd|token|secret|key)["']\]?\s*=|\bvalue["']?\s*:[^\n]{0,80}|(?:bcrypt|jwt)\b|\b(?:hash-password|--plaintext)\b|password from\b|login is\b|\bpassword\s+[a-z]+\d/i,
	/identified by|\b(?:auth|login|createUser|changeUserPassword)\b\s*(?:\(|=\s*\(|\s["'])|\bredis\S*\b[^\n]{0,200}\sauth\s|\b(?:key|auth|pw|pwd|psw|tok)\s*[:=]\s*["'(]/i,
	/\bsudo\b[^\n]{0,200}\s-S\b|<<<|\b(?:zip|7z|7za|ldapsearch|mosquitto_\w+|smbclient|rclone|ssh-keygen|htpasswd|chpasswd|sshpass|vault|wg|nmcli|lftp|gpg|aws configure set)\b/,
	/\bopenssl\b[^\n]{0,200}\s-(?:k|K|pass\w*|macopt|hmac)\b|hmac|\bsecrets?\s+set\b|_authToken|aws_secret|\bpasswd\b/i,
	/\b(?:curl|wget|https?|xh)\b[^\n]{0,400}\s(?:-[a-zA-Z]*[ub]|--user|--cookie|--proxy-user|-a|--auth)(?:[\s=]+|(?=["']))(?!["']?(?:\s*V\s*|[\w.-]{1,40})?:(?:\s*V\s|\$\())(?!["']?\s*V\s*["']?(?:\s|$))(?!["']?[\w./-]*cookies?[\w.-]*["']?(?:\s|$))\S/,
	/\b(?:mysql\w*|mariadb\w*|mycli|mongo\w*|docker|podman|helm|skopeo|npm|az)\b[^\n]{0,300}\s-p\s*(?!["']?\s*(?:V\s|\$\())(?!\d+(?::\d+)*\b|127\.|0\.0|\[?::|[\w.-]+\s+(?:up|down|ps|logs|exec|config|pull|build|restart|stop|rm|run)\b)\S/,
	/\bredis-cli\b[^\n]{0,200}\s-a\b(?!\s*["']?\s*V)|\bpsql\b[^\n]{0,300}\bpassword\b/i,
	/:\/\/[^\s/@"']{0,80}:(?!\s*V\s*@)[^\s@]{1,200}@|\/bot\d+:|webhooks?\/|\/invite\/|-----BEGIN|[?&](?:key|sig|signature|code|auth|pw|sid|t)=(?!\s*V)[^\s&]/i,
	/\b(?:basic|bearer|digest)\s+(?!\s*V\s)[A-Za-z0-9+/_.=~-]{6,}|\bcookie\b\s*[:=]|x-auth\w*["']?\s*:\s*(?!\s*V)\S/i,
	/\b(?:cqlsh|influx|sqlcmd)\b[^\n]{0,200}\s-[pP]\s*\S|\bsu\s+-c\b|--stdin\b|\bset-password\b|\badd_user\b|\balias set\b|\bvariable set\b|--from-literal|--build-arg\s+\w*(?:LICENSE|KEY|TOKEN|PASS)|user\.password/i,
	/\bcrypt\(|\bconnect\(\s*["'][^)]*,\s*["'][^)]*\)|superuser|check_password|\bcreds?\b\s*=|<password>|\$(?:apr1|2[aby]|5|6)\$|^[^\s:]+:\d+:[^\s:]*:[^\s:]*:\S+$|admin \/ \S|default password|insert into \w*(?:token|secret|password|cred)/im,
	/\bauthorization["'\]]*\s*[:=]\s*["']?(?!\s*(?:(?:bearer|basic|token|apikey)\s+)?["']?\s*(?:V\s|f?["']?(?:Bearer|token)\s*\{))\S/i,
	// writing to, or looking for a value in, a file that holds secrets
	/(?:>>?\s*["']?|\btee\s+(?:-a\s+)?["']?|\bsed\s+(?:-[a-zA-Z]+\s+){0,3}-i[^;&\n]{0,400}\s["']?)[^\s;|&"'>]{0,200}(?:\.env\b|secrets?\/|\.netrc|\.pgpass|credentials|id_rsa|id_ed25519)/i,
	// a literal piped into a sign-in or a secret store; a user and password glued to the option
	/\b(?:echo|printf)\s+(?:-\w+\s+|["']?%s(?:\\n)?["']?\s+)*(?!["']?\s*V\s*["']?\s*\|)[^\n|]*\|[^\n|;&]{0,40}\b(?:login|auth|secrets?|registry|credential\w*)\b/i,
	/\b(?:curl|xh)\b[^\n]{0,400}\s-[a-zA-Z]*u["']?[^\s"':]+:(?!\s*V\s)\S/,
	/(?:TOKENS?|PASSWORDS?|SECRETS?|KEYS)=(?!["']?\s*(?:V\s|N\s|\$\())[^\s;&|)]/,
	/\bsignature=/i, /[A-Z](?:PASS(?:WORD|WD)?|SECRET|TOKEN|KEY)S?=(?!["']?\s*(?:V\s|N\s|\$\())[^\s;&|)]/,
	/(?:grep|rg|awk)\b[^\n|;&]{0,200}(?=[^\s]*\d)[a-z]+\d\w*[^\n|;&]{0,200}\.env\b/,
	/\bbase64\s+(?:-d|-D|--decode)|\b(?:create[-_]?(?:admin|user)|adduser|set[-_]?password|reset[-_]?password)\b/i,
	/\b(?:sk|pk|rk|whsec|ghp|gho|ghu|ghs|ghr|github_pat|glpat|glrt|xox[abprs]|hf|npm|pypi|tok|key|dop_v1|ya29)[-_][A-Za-z0-9]{2}[-_A-Za-z0-9]{2,}|\b(?:AKIA|ASIA|AIza|eyJ)[-_A-Za-z0-9.]{8,}/,
];
/** A word with digits at its end, as people's passwords are. */
const LITERAL = /(?<![\w./@-])(?!abc1234)(?:\$?[A-Za-z]{3,}[-_]?\d{3,}[a-z]{0,2})(?![\w./:-])|[A-Za-z]{3,}-\d{3,}-[a-z]{2,}|[A-Z_]{2,}(?:KEY|PAT|ENCRYPTION)=(?!["']?\s*(?:V\s|N\s|\$\())\S/;
const entropy = (s) => { const n = {}; for (const c of s) n[c] = (n[c] ?? 0) + 1; return -Object.values(n).reduce((t, k) => t + (k / s.length) * Math.log2(k / s.length), 0); };
/** A piece that looks generated: letters and digits mixed, or case mixed with no word shape. */
const random = (s) => (s.length >= 12 && /\d/.test(s) && /[A-Za-z]/.test(s) && entropy(s) >= 3 && ((s.match(/\d/g) ?? []).length >= 3 || (/[a-z]/.test(s) && /[A-Z]/.test(s)))) || (s.length >= 16 && (s.match(/[a-z][A-Z]|[A-Z]{2}[a-z]/g) ?? []).length >= 4 && entropy(s) >= 3.5);
const IDS = (t) => t
	.replace(/\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b/gi, "SOMEUUID")
	.replace(/\b(?:cmsg|session|trig|run|call|toolu|msg|chan|user|file)_[A-Za-z0-9]{10,64}\b/g, "SOMEID")
	.replace(/\bsha256:[0-9a-f]{12,64}\b/gi, "sha256:SOMEHEX")
	.replace(/\b(?:[0-9a-f]{40}|[0-9a-f]{7,12})\b(?=[\s"':.^~)]|$)/g, (x) => (/\d/.test(x) && /[a-f]/.test(x) ? "abc1234" : x))
	.replace(/[\w.+-]{1,64}@[\w-]{1,64}(?:\.[\w-]{1,64}){0,4}\.[a-z]{2,12}\b/gi, (x) => (/^git@/.test(x) ? x : "someone@example.org"));
const branch = (t) => t.replace(/\b(?:claude|feat|fix|chore)\/[\w./-]+/g, " ");
const MIXED = /^(?=.{7,}$)(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[^.]*$|^(?=.{7,}$)(?=.*[A-Za-z])(?=.*\d)(?=.*[!#$%^*?~+])[^.]*$/;
const mixed = (t) => branch(t).split(/[\s"'`=;|&()<>,{}\[\]\/\\:@]+/).some((w) => MIXED.test(w));
const lent = (t) => [...t.matchAll(/(?:^|[\s;&|(])([A-Za-z_]\w*)=(["']?)(?![$`"'])([^\s"';&|]{4,})\2(?=[\s;&|)]|$)/g)].some(([, name]) => new RegExp(`(?:authorization|private-token|x-[a-z-]+|bearer|cookie)[^\\n]{0,40}\\$\\{?${name}\\b|\\s-{1,2}(?:u|user|p|pass\\w*)[\\s=]*["']?[^\\s"']{0,40}\\$\\{?${name}\\b|(?:PASS\\w*|TOKEN|SECRET|KEY)=["']?\\$\\{?${name}\\b|:\\$\\{?${name}\\}?@`, "i").test(t));
const odd = (t) => (branch(t).match(/[A-Za-z0-9+/_=~-]{12,}/g) ?? []).some((run) => run.split(/[/_=~+-]/).some(random) || (!/^\/?(?:[\w.-]+\/)+/.test(run) && /[+/]/.test(run) && random(run)));
const plain = (t) => String(t ?? "").replace(/[\u0000-\u0008\u000b-\u001f\u007f\u200b-\u200f\u2028-\u202e]/g, " ");

/** The command as it may be stored and sent, or null: left out. */
export function cleanCommand(text) {
	const raw = plain(text);
	if (raw.length > 12000) return null;
	const t = IDS(raw), n = neutral(t);
	return /=\s*'\$[A-Za-z]|\$(?:apr1|2[aby]|5|6)\$/.test(t) || GATE.some((r) => r.test(n)) || LITERAL.test(n) || odd(n) || mixed(n) || lent(t) ? null : t;
}
/** Why it is left out: fixed words and numbers of the rules above, nothing of the command. */
export const reasons = (text) => {
	const raw = plain(text), t = IDS(raw), n = neutral(t);
	if (raw.length > 12000) return ["too long"];
	return [...GATE.map((r, i) => r.test(n) && `rule ${i}`), LITERAL.test(n) && "word with digits", odd(n) && "looks generated", mixed(n) && "mixed like a password", lent(t) && "value used as a credential", /=\s*'\$[A-Za-z]|\$(?:apr1|2[aby]|5|6)\$/.test(t) && "starts with a dollar sign"].filter(Boolean);
};
export const why = (text) => { const n = neutral(IDS(plain(text))); return [...GATE.map((r, i) => [i, r.exec(n)?.[0]]).filter((x) => x[1]), LITERAL.exec(n)?.[0], odd(n) && "odd", mixed(n) && "mixed", lent(plain(text)) && "lent"].filter(Boolean); };

const WORD = new RegExp(`(?<![A-Za-z])(?:${CRED.replace("tokens?", "token").replace("|codice", "|codici?e?").replace("|chiave", "|chiav[ei]")}|keys?|login|accesso|entra con|accedi|codes?|segret[oi]|utente|username)(?![A-Za-z])|(?:password|secret|token|key)s?\\b`, "i");
/** What someone wrote, without the paragraphs that name a credential and the one after each. */
export function cleanWords(text) {
	const raw = plain(text);
	if (/-----BEGIN/.test(raw)) return "[message left out]";
	const out = []; let skip = false;
	for (const para of raw.slice(0, 20000).split(/\n\s*(?:```\w*\s*)?\n|\n?```\w*\n?/)) {
		if (!para.trim()) continue;
		const t = IDS(para), hit = WORD.test(t);
		if (skip || hit || para.length > 6000 || GATE.some((r) => r.test(neutral(t))) || odd(t) || mixed(t)) out.push("[paragraph left out]");
		else out.push(t.replace(/\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b|\+?\b\d(?:[ -]?\d){5,}\b/g, "NUMBER").replace(/[^\s"'`()<>,;|]{6,}/g, (w) => (/^[A-Za-z]{3,}[\W_]?\d{2,}\W?$/.test(w) ? "SOMEWORD" : w)));
		skip = hit;
	}
	return out.join("\n\n");
}

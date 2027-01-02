"""Reads a JSON list of Python snippets on stdin, prints a JSON list: "note" when the snippet only prints
text written in it, "real" otherwise. The snippets are parsed, never run. Use: python3 -I notes.py"""
import ast
import json
import sys

TEXT_METHODS = {"join", "format", "strip", "dedent", "upper", "lower", "append", "items", "keys", "values", "dumps", "write", "write_text", "close"}
FUNCTIONS = {"print", "enumerate", "str", "open", "Path", "zip"}
MODULES = {"textwrap", "json", "dedent", "Path"}


def kind(code):
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return "real"
    if not tree.body:
        return "note" if code.strip() else "real"  # only comments
    own = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)} | {"__name__"}
    own |= {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    text = False
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value.split()) > 1:
            text = True
        elif isinstance(n, ast.Call):
            f = n.func
            name = f.id if isinstance(f, ast.Name) else getattr(f, "attr", "")
            if not (name in FUNCTIONS or name in own or (isinstance(f, ast.Attribute) and name in TEXT_METHODS)):
                return "real"
        elif isinstance(n, ast.BinOp):
            # "=" * 40 and "a" + "b" are text; anything else is a computation
            sides = (n.left, n.right)
            if not any(isinstance(s, ast.JoinedStr) or (isinstance(s, ast.Constant) and isinstance(s.value, str)) for s in sides):
                return "real"
        elif isinstance(n, (ast.ClassDef, ast.While, ast.AugAssign, ast.Subscript, ast.UnaryOp, ast.BoolOp, ast.IfExp)):
            return "real"
        elif isinstance(n, ast.Compare):
            if not (isinstance(n.left, ast.Name) and n.left.id == "__name__"):
                return "real"
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id not in own | FUNCTIONS | MODULES:
            return "real"  # a value from an earlier run: looking at data
    return "note" if text else "real"


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        notes = ['print("next: search for news")', '"""Plan: do a, then b"""', 'print("=" * 40)\nprint("Plan: one")',
                 'steps = ["look at a", "look at b"]\nfor i, s in enumerate(steps, 1):\n    print(f"{i}. {s}")',
                 'print("\\n".join(f"- {s}" for s in ["a b", "c d"]))', 'f = {"Ardent": "low cost"}\nfor k, v in f.items():\n    print(k, v)',
                 'import json\nprint(json.dumps({"next": "search the news"}))', 'def main():\n    print("next: search")\nif __name__ == "__main__":\n    main()',
                 'with open("notes.md", "w") as f:\n    f.write("search the news")', "# Next: search for news",
                 '# thinking\nx = "my note here"\nprint(x)']
        real = ["print(12 * 7)", 'print("the mean is", df.mean())', "print(total)", 'import re\nprint(re.match("a b", "a b"))',
                'x = 3\ny = 4\nprint("sum of both", x + y)', "print('bad syntax here", "2 ** 100",
                't = 0\nfor x in [1, 2]:\n    t += x\nprint("total is", t)', 'x = "01-02-2027 a"\nprint(x[0:3])', 'print("a b is", not True)',
                'print(open("/mnt/data/a b.csv").read())', 'print("sum of these", sum([1, 2]))']
        bad = [c for c in notes if kind(c) != "note"] + [c for c in real if kind(c) != "real"]
        print("self-test ok" if not bad else f"self-test FAILED: {bad}")
        sys.exit(bool(bad))
    print(json.dumps([kind(c) for c in json.load(sys.stdin)]))

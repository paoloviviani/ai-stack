"""Reads a JSON list of Python snippets on stdin, prints a JSON list: "note" when the snippet only prints
text written in it, "real" otherwise. The snippets are parsed, never run. Use: python3 -I notes.py"""
import ast
import json
import sys

TEXT_METHODS = {"join", "format", "strip", "dedent", "upper", "lower", "append"}


def kind(code):
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return "real"
    own = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    text = False
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value.split()) > 1:
            text = True
        elif isinstance(n, ast.Call):
            f = n.func
            name = f.id if isinstance(f, ast.Name) else getattr(f, "attr", "")
            if not (name in {"print", "enumerate"} or (isinstance(f, ast.Attribute) and name in TEXT_METHODS)):
                return "real"
        elif isinstance(n, ast.BinOp):
            # "=" * 40 and "a" + "b" are text; anything else is a computation
            sides = (n.left, n.right)
            if not any(isinstance(s, ast.JoinedStr) or (isinstance(s, ast.Constant) and isinstance(s.value, str)) for s in sides):
                return "real"
        elif isinstance(n, (ast.Compare, ast.FunctionDef, ast.ClassDef, ast.While, ast.With, ast.comprehension)):
            return "real"
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id not in own | {"print", "enumerate", "textwrap", "dedent"}:
            return "real"  # a value from an earlier run: looking at data
    return "note" if text else "real"


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        notes = ['print("next: search for news")', '"""Plan: do a, then b"""', 'print("=" * 40)\nprint("Plan: one")',
                 'steps = ["look at a", "look at b"]\nfor i, s in enumerate(steps, 1):\n    print(f"{i}. {s}")',
                 '# thinking\nx = "my note here"\nprint(x)']
        real = ["print(12 * 7)", 'print("the mean is", df.mean())', "print(total)", 'import re\nprint(re.match("a b", "a b"))',
                'x = 3\ny = 4\nprint("sum of both", x + y)', "print('bad syntax here", "2 ** 100"]
        bad = [c for c in notes if kind(c) != "note"] + [c for c in real if kind(c) != "real"]
        print("self-test ok" if not bad else f"self-test FAILED: {bad}")
        sys.exit(bool(bad))
    print(json.dumps([kind(c) for c in json.load(sys.stdin)]))

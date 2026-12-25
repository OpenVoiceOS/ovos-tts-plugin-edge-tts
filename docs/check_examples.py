"""Compare the tables and examples on the pages with the source. Exit 1 on a difference.

    python3 docs/check_examples.py

It reads the files as text and as syntax trees. It does not import the package.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
         for p in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]}
SOURCE = (ROOT / "ovos_tts_plugin_edge_tts" / "__init__.py").read_text(encoding="utf-8")
DOCKERFILE = (ROOT / "Dockerfile").read_text(encoding="utf-8")
WORKFLOW = (ROOT / ".github" / "workflows" / "docker.yml").read_text(encoding="utf-8")
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]

LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE",
           "nl-NL", "da-DK", "kab", "hi-IN", "bn-IN", "mwr"]
UNLISTED_EXAMPLE = "en-US-EmmaMultilingualNeural"

errors = []
compared = 0


def check(where, expected, found):
    global compared
    compared += 1
    if expected != found:
        errors.append(f"{where}\n  source: {expected}\n  page:   {found}")


def rows(page, header):
    """The cells of each row of the table that starts with this header line."""
    body = PAGES[page].split(f"\n{header}\n")[1].split("\n\n")[0]
    return [[cell.strip() for cell in row.strip("|").split("|")] for row in body.splitlines()[1:]]


tree = ast.parse(SOURCE)
voices = next(ast.literal_eval(node.value) for node in tree.body
              if isinstance(node, ast.Assign) and node.targets[0].id == "VOICES")
classes = {node.name: node for node in tree.body if isinstance(node, ast.ClassDef)}
methods = {node.name: node for node in classes["EdgeTTSPlugin"].body
           if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
config = {call.args[0].value: call.args[1].value
          for call in ast.walk(methods["__init__"])
          if isinstance(call, ast.Call) and ast.unparse(call.func) == "self.config.get"}

# configuration keys, defaults and the mycroft.conf block
table = {row[0].strip("`"): row[1].strip("`")
         for row in rows("README.md", "| Key | Default | Effect |")}
check("README.md key table", config, table)
block = json.loads(re.search(r"```json\n(.*?)```", PAGES["README.md"], re.S).group(1))["tts"]
module = block["module"]
check("README.md tts.module", list(PROJECT["entry-points"]["opm.tts"]), [module])
for key, value in block[module].items():
    check(f"README.md config value {key}", config.get(key), value)
check("README.md install line", True,
      f"uv pip install --prerelease=allow {PROJECT['name']}\n" in PAGES["README.md"])

# leader language table
language_rows = rows("docs/voices.md", "| Language | First voice | Other voices |")
check("docs/voices.md language order", LEADERS, [row[0] for row in language_rows])
for lang, first, others in language_rows:
    names = re.findall(r"`([^`]+)`", f"{first} {others}")
    check(f"docs/voices.md {lang}", voices.get(lang, []), names)
    check(f"docs/voices.md {lang} support", lang not in voices, first == "not supported")
count = int(re.search(r"has (\d+) language tags", PAGES["docs/index.md"]).group(1))
check("docs/index.md language tag count", len(voices), count)

# each voice name on a page is in the table, except the example of a voice that is not
listed = {name for names in voices.values() for name in names}
check("unlisted example voice is unlisted", False, UNLISTED_EXAMPLE in listed)
for page, text in PAGES.items():
    for name in set(re.findall(r"\b[a-z]{2,3}-[A-Z]{2}-\w+Neural\b", text)) - {UNLISTED_EXAMPLE}:
        check(f"{page} voice {name}", True, name in listed)

# method signatures
members = {row[0].strip("`").split("(")[0]: row[0].strip("`")
           for row in rows("docs/python.md", "| Member | What it does |")}
for name in ("get_tts", "stream_tts"):
    args = methods[name].args
    defaults = [None] * (len(args.args) - len(args.defaults)) + args.defaults
    signature = ", ".join(a.arg if d is None else f"{a.arg}={ast.unparse(d)}"
                          for a, d in zip(args.args[1:], defaults[1:]))
    check(f"docs/python.md {name}", f"{name}({signature})", members.get(name))
check("error base class", ["RuntimeError"],
      [ast.unparse(base) for base in classes["EdgeTTSNoAudioError"].bases])

# container page
server = PAGES["docs/server.md"]
voice = re.search(r"ARG EDGE_VOICE=(\S+)", DOCKERFILE).group(1)
port = re.search(r"EXPOSE (\d+)", DOCKERFILE).group(1)
check("docs/server.md EDGE_VOICE default", True, f"Its default is `{voice}`" in server)
check("docs/server.md port", True, f"-p {port}:{port}" in server and f"localhost:{port}/" in server)
check("docs/server.md image tag", True,
      "ovos-tts-plugin-edge-tts:dev" in server and "type=raw,value=dev," in WORKFLOW)
check("Dockerfile starts with --cache", True, '"--cache"' in DOCKERFILE)

# Python examples: they compile and they import names that the module defines
defined = set(classes) | {"VOICES"}
for page, text in PAGES.items():
    for number, code in enumerate(re.findall(r"```python\n(.*?)```", text, re.S), 1):
        compile(code, f"{page} example {number}", "exec")
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, ast.ImportFrom) and node.module == "ovos_tts_plugin_edge_tts":
                for alias in node.names:
                    check(f"{page} import {alias.name}", True, alias.name in defined)

print(f"compared {compared} items on {len(PAGES)} pages with the source")
print("not run: the Python, curl and docker examples (they need the package and the network)")
for error in errors:
    print(error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)

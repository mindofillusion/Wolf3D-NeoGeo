"""Observer la première règle CCR de P49 sans changer les substitutions.

Préparer une copie de l'adaptateur dans une construction isolée. Analyser les
fichiers normalisations sur le banc. Chaque ligne capture l'entrée de normalize.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import sys


def instrument(source):
    call = "s=repair(normalize(s))"
    if source.count(call) != 1 or "import bool68\n" in source:
        raise ValueError("Adaptateur inconnu ou déjà instrumenté")
    return source.replace(call, '''import bool68
with Path(__file__).with_name("normalisations").open("a") as log:
 import json
 print(json.dumps([str(Path(bool68.__file__).resolve()),str(Path(__file__).resolve()),s]),file=log)
s=repair(normalize(s))''')


def first_rule(source):
    # Lire la règle du module capturé, sans importer ni exécuter ce fichier.
    node, = [f for f in ast.parse(source).body
             if isinstance(f, ast.FunctionDef) and f.name == "normalize"]
    stmt = node.body[0]
    if not (isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Call)
            and ast.unparse(stmt.value.func) == "re.sub" and len(stmt.value.args) == 3
            and ast.unparse(stmt.value.args[2]) == "s"):
        raise ValueError("La première substitution de normalize a changé")
    pattern, replacement = map(ast.literal_eval, stmt.value.args[:2])
    if not all(token in pattern for token in ("move\\.l", "eq|ne", "lt|ge|gt|le")) or replacement.count("movem.l") != 2:
        raise ValueError("Substitution MOVE/MOVEM non reconnue")
    return re.compile(pattern)


def sites(rule, source):
    labels = re.compile(r"(?m)^([a-zA-Z_][\w.$]*):")
    for match in rule.finditer(source):
        offset = match.start() + len(match[0]) - len(match[0].lstrip())
        label = "<inconnue>"
        for name in labels.finditer(source, 0, offset):
            label = name[1]
        end = source.find("\n", match.end())
        yield dict(fonction=label, ligne=source.count("\n", 0, offset) + 1,
                   extrait=source[offset:end if end >= 0 else None])


def report(folder):
    rule = first_rule((folder / "bool68.py").read_text(encoding="utf-8"))
    lines = (folder / "normalisations").read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError("Aucune invocation capturée")
    records = []
    for line in lines:
        module, adapter, source = json.loads(line)
        if Path(adapter).name != "adapter.py" or Path(module) != Path(adapter).with_name("bool68.py"):
            raise ValueError("Le module chargé ne se trouve pas à côté de l'adaptateur")
        hits = list(sites(rule, source))
        records.append(dict(module=module, sha256=hashlib.sha256(source.encode()).hexdigest(),
                            nombre=len(hits), sites=hits))
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    args = parser.add_subparsers(dest="action", required=True)
    capture = args.add_parser("preparer", help="Émettre un adaptateur instrumenté sur la sortie standard")
    capture.add_argument("source", type=Path)
    read = args.add_parser("lire", help="Analyser un ou plusieurs dossiers de compilation")
    read.add_argument("dossiers", nargs="+", type=Path)
    options = parser.parse_args()
    if options.action == "preparer":
        sys.stdout.write(instrument(options.source.read_text(encoding="utf-8")))
        return 0
    reports = {str(d): report(d) for d in options.dossiers}
    print(json.dumps(reports, ensure_ascii=False, indent=2))
    return 2 if any(r["nombre"] for rows in reports.values() for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())

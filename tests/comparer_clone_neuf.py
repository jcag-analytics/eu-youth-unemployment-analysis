"""Compare les sorties des cellules de code des notebooks de notebooks/ à celles du même notebook dans un commit de base.

But : vérifier, après avoir exécuté les quatre notebooks (dans un clone neuf, par exemple), que les sorties des 40 cellules de code
sont identiques à celles du commit de base. Seule différence admise : dans les cellules 3 et 5 du notebook 04, une ligne « Date: » et
une ligne « Time: » du résumé de régression de statsmodels (DEV-025).

Usage, depuis la racine du dépôt, après exécution des notebooks :
    python tests/comparer_clone_neuf.py COMMIT_DE_BASE
Code retour : 0 si conforme, 1 sinon (les différences refusées sont affichées).

Limite héritée de la commande 5 (DEV-022) : compare les sorties des cellules de code, pas les cellules de texte, ni l'ordre des sorties,
ni les fichiers CSV et PNG.
"""
import difflib, glob, hashlib, json, os, re, subprocess, sys
BASE = sys.argv[1]
# Seules différences admises : la date et l'heure écrites par statsmodels (une ligne « Date: » et une ligne « Time: » du résumé de régression), dans les
# cellules 3 et 5 du notebook 04 (clé : deux premiers caractères du nom du notebook, valeur : numéros de cellule).
ALLOWED_TIME_CELLS = {"04": [3, 5]}
# Ligne d'heure du résumé statsmodels, et son masque : seules les heures sont remplacées, le reste de la ligne est comparé.
TIME_LINE = re.compile(r"(?m)^(Time:\s+)\d\d:\d\d:\d\d")
TIME_MASK = r"\1HH:MM:SS"
DATE_TEXT = r"[A-Za-z]{3}, \d\d [A-Za-z]{3} \d{4}"
DATE_LINE = re.compile(r"(?m)^(Date:\s+)" + DATE_TEXT)
DATE_MASK = r"\1DATE"
def old(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"]).decode("utf-8")
def new(path):
    return open(path, encoding="utf-8").read()
def cells(text):
    return [c for c in json.loads(text)["cells"] if c["cell_type"] == "code"]
def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
def signature(cell):
    """Sorties d'une cellule : texte de chaque flux (stdout, stderr) concaténé ; pour les autres sorties, text/plain
    (et tout type non image) tel quel, SHA256 des images ; les erreurs par leur nom et leur message."""
    streams, others = {}, []
    for out in cell["outputs"]:
        if out["output_type"] == "stream":
            streams[out["name"]] = streams.get(out["name"], "") + "".join(out["text"])
        elif out["output_type"] == "error":
            others.append(("error", out["ename"], out["evalue"]))
        else:
            for mime, value in sorted(out["data"].items()):
                value = "".join(value) if isinstance(value, list) else value
                others.append((out["output_type"], mime, sha(value) if mime.startswith("image/") else value))
    return streams, others
def render(sig):
    streams, others = sig
    lines = [f"{name}| {line}" for name in sorted(streams) for line in streams[name].split("\n")]
    return lines + [f"{o[0]}:{o[1]}| {line}" for o in others for line in o[2].split("\n")]
examined, identical, admitted, refused, ok = 0, 0, [], [], True
for path in sorted(p.replace(os.sep, "/") for p in glob.glob("notebooks/*.ipynb")):
    a, b = cells(old(path)), cells(new(path))
    ok = ok and len(a) == len(b)
    book, same = os.path.basename(path)[:2], 0
    for x, y in zip(a, b):
        cell, sx, sy = x["execution_count"], signature(x), signature(y)
        examined += 1
        if sx == sy:
            identical, same = identical + 1, same + 1
            continue
        if cell in ALLOWED_TIME_CELLS.get(book, []) and sx[1] == sy[1] and sx[0].keys() == sy[0].keys():
            lx, ly = sx[0].get("stdout", "").split("\n"), sy[0].get("stdout", "").split("\n")
            changed = [(p, q) for p, q in zip(lx, ly) if p != q]
            dates = [(p, q) for p, q in changed if DATE_LINE.match(p) and DATE_LINE.sub(DATE_MASK, p) == DATE_LINE.sub(DATE_MASK, q)]
            times = [(p, q) for p, q in changed if TIME_LINE.match(p) and TIME_LINE.sub(TIME_MASK, p) == TIME_LINE.sub(TIME_MASK, q)]
            if (len(lx) == len(ly) and len(changed) == 2 and len(dates) == 1 and len(times) == 1
                    and sx[0].get("stderr") == sy[0].get("stderr")):
                found = lambda line: re.search(DATE_TEXT, line).group(0)
                admitted.append(f"{book} [{cell}] : Date {found(dates[0][0])} -> {found(dates[0][1])} ; "
                                f"Time {times[0][0].split()[1]} -> {times[0][1].split()[1]}")
                continue
        refused.append((book, cell, list(difflib.unified_diff(render(sx), render(sy), BASE, "dossier", n=0, lineterm=""))))
    print(f"{os.path.basename(path)} : {len(a)} contre {len(b)} cellules de code, {same} sans aucune différence")
ok = ok and not refused
print("cellules de code examinées :", examined, "| sorties identiques :", identical)
print("différences admises (une ligne « Date: » et une ligne « Time: » de statsmodels, cellules 3 et 5 du notebook 04) :", len(admitted))
for line in admitted:
    print("  ", line)
print("différences non admises :", len(refused) or "aucune")
for book, cell, lines in refused:
    print(f"  notebook {book} cellule [{cell}] :")
    for line in lines:
        print("     ", line)
print("conforme :", ok)
sys.exit(0 if ok else 1)

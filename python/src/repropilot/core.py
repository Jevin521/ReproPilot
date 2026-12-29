import ast
import hashlib
import json
import os
import re
import sys
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def evidence(kind, **fields):
    body = {"kind": kind, **fields}
    return {"id": digest(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()), **body}


def paper(path):
    import fitz
    p = Path(path)
    if p.stat().st_size > 30_000_000:
        raise ValueError("PDF exceeds 30 MB")
    raw = p.read_bytes()
    items = []
    sha = digest(raw)
    with fitz.open(stream=raw, filetype="pdf") as doc:
        if len(doc) > 300:
            raise ValueError("PDF exceeds 300 pages")
        for i, page in enumerate(doc):
            text = page.get_text()[:12000]
            items.append(evidence("paper", sha256=sha, page=i+1, text=text))
    return {"pages": items, "warning": "Text extraction may omit equations and tables."}


def paper_excerpt(path, page=1, offset=0, chars=3000):
    import fitz
    p = Path(path)
    if p.stat().st_size > 30_000_000:
        raise ValueError("PDF exceeds 30 MB")
    if type(page) is not int or type(offset) is not int or type(chars) is not int:
        raise ValueError("Page, offset and chars must be integers")
    if page < 1 or offset < 0 or not 1 <= chars <= 3000:
        raise ValueError("Invalid page range")
    raw = p.read_bytes()
    with fitz.open(stream=raw, filetype="pdf") as doc:
        if len(doc) > 300 or page > len(doc):
            raise ValueError("Page out of range")
        text = doc[page-1].get_text()
        if offset > len(text):
            raise ValueError("Offset out of range")
        excerpt = text[offset:offset+chars]
        next_cursor = ({"page":page,"offset":offset+len(excerpt)} if offset+len(excerpt)<len(text)
                       else {"page":page+1,"offset":0} if page<len(doc) else None)
        return {"total_pages":len(doc), "pages":[evidence("paper", sha256=digest(raw),
                page=page, offset=offset, text=excerpt)], "next":next_cursor}

def repository(path):
    root = Path(path).resolve()
    if not root.is_dir():
        raise ValueError("Repository directory missing")
    records = []
    entrypoints = []
    count = 0
    for base, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in {".git", ".venv", "__pycache__", "node_modules"} and not (Path(base)/d).is_symlink())
        for name in sorted(files):
            p = Path(base)/name
            if p.is_symlink() or p.suffix not in {".py", ".toml", ".txt", ".md", ".rst", ".yml", ".yaml"}:
                continue
            count += 1
            if count > 2000:
                raise ValueError("Repository file limit exceeded")
            if p.stat().st_size > 500_000:
                continue
            raw = p.read_bytes()
            text = raw.decode("utf-8", errors="replace")
            rel = str(p.relative_to(root))
            if p.suffix == ".py":
                try:
                    tree = ast.parse(text, filename=rel)
                    for node in ast.walk(tree):
                        if (isinstance(node, ast.If) and isinstance(node.test, ast.Compare)
                            and isinstance(node.test.left, ast.Name) and node.test.left.id == "__name__"
                            and any(isinstance(v, ast.Constant) and v.value == "__main__" for v in node.test.comparators)):
                            entrypoints.append(evidence("entrypoint_candidate", path=rel,
                                                        sha256=digest(raw), line=node.lineno))
                except (SyntaxError, RecursionError):
                    pass
            records.append(evidence("repository", path=rel, sha256=digest(raw),
                                    start_line=1, end_line=max(1,len(text.splitlines())),
                                    excerpt=text[:2000]))
    return {"files": records, "entrypoint_candidates": entrypoints, "snapshot_sha256": digest(json.dumps([(r["path"],r["sha256"]) for r in records],sort_keys=True).encode())}


def environment(path):
    root = Path(path).resolve()
    import platform
    import shutil
    observations = [evidence("environment", check="host_python", value=sys.version.split()[0]),
                    evidence("environment", check="platform", value=platform.platform()),
                    evidence("environment", check="docker_cli", value=bool(shutil.which("docker")))]
    for name in ("pyproject.toml", "requirements.txt"):
        p = root/name
        if p.is_file() and not p.is_symlink() and p.stat().st_size < 500_000:
            raw = p.read_bytes()
            observations.append(evidence("dependency_declaration", path=name, sha256=digest(raw),
                                         text=raw.decode(errors="replace")))
    return {"observations": observations, "status": "unknown",
            "reason": "Declared dependencies require review against the target runtime."}


def compare(reference, actual, atol=0.0, rtol=0.0):
    import math
    if not math.isfinite(atol) or not math.isfinite(rtol) or min(atol,rtol)<0:
        raise ValueError("Invalid tolerance")
    rows = []
    for key, expected in reference.items():
        observed = actual.get(key)
        valid = lambda x: type(x) in (int,float) and math.isfinite(x)
        status = "unknown"
        if valid(expected) and valid(observed):
            status = "pass" if math.isclose(expected, observed, abs_tol=atol, rel_tol=rtol) else "fail"
        rows.append({"metric":key,"reference":expected,"actual":observed,"status":status,
                     "atol":atol,"rtol":rtol})
    return {"metrics":rows, "scope":"numeric comparison only",
            "warning":"Confirm dataset, split, seed, units and evaluation protocol before claiming reproduction.",
            "evidence":[evidence("comparison", **row) for row in rows]}


def compare_artifacts(path, atol=0.0, rtol=0.0):
    root = Path(path).resolve(strict=True)
    artifacts = []
    for name in ("reference.json", "actual.json"):
        p = root / name
        if p.is_symlink() or not p.is_file() or p.stat().st_size > 1_000_000:
            raise ValueError("Expected regular JSON artifacts under 1 MB")
        raw = p.read_bytes()
        data = json.loads(raw)
        if not isinstance(data.get("metrics"), dict):
            raise ValueError("Artifact must contain a metrics object")
        artifacts.append((data, evidence("run_artifact", path=name, sha256=digest(raw))))
    reference, actual = artifacts[0][0], artifacts[1][0]
    a, b = reference.get("protocol"), actual.get("protocol")
    if not isinstance(a, dict) or not isinstance(b, dict) or not a or not b:
        protocol_status = "unknown"
    elif a != b:
        protocol_status = "fail"
    elif not {"dataset", "dataset_sha256", "seed", "test_size", "stratified"}.issubset(a):
        protocol_status = "unknown"
    else:
        protocol_status = "pass"
    numeric = compare(reference["metrics"], actual["metrics"], atol, rtol)
    return {"sources": [x[1] for x in artifacts], "protocol_status": protocol_status,
            "numeric": numeric,
            "reproduction_status": "unknown",
            "reason": "A matching protocol and numeric values alone cannot establish paper reproduction."}


def inspect_panel(path):
    import csv
    from collections import Counter
    p = Path(path)
    if p.stat().st_size > 5_000_000:
        raise ValueError("CSV exceeds 5 MB")
    raw = p.read_bytes()
    reader = csv.DictReader(raw.decode("utf-8-sig").splitlines())
    required = {"firm", "year", "invest", "value", "capital"}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError("Expected firm, year, invest, value and capital columns")
    rows = list(reader)
    if len(rows) > 100000:
        raise ValueError("Too many rows")
    keys = [(r["firm"], r["year"]) for r in rows]
    years = [int(r["year"]) for r in rows]
    import math
    invalid = sum(not math.isfinite(float(r[k])) for r in rows for k in ("invest","value","capital"))
    return {"rows":len(rows),"firms":len(Counter(r["firm"] for r in rows)),
            "years":[min(years),max(years)] if years else [],
            "duplicate_firm_years":len(keys)-len(set(keys)),"nonfinite_values":invalid,
            "evidence":evidence("panel_csv",path=p.name,sha256=digest(raw))}


def inspect_regression(path):
    p = Path(path)
    if p.stat().st_size > 100_000:
        raise ValueError("Regression artifact exceeds 100 KB")
    raw = p.read_bytes()
    data = json.loads(raw)
    if not all(k in data for k in ("paper","data","model","estimates","comparison","status")):
        raise ValueError("Incomplete regression artifact")
    return {"report":data,"evidence":evidence("regression_artifact",path=p.name,sha256=digest(raw))}


def dispatch(request):
    op = request["operation"]
    args = request.get("input", {})
    if op == "healthcheck":
        return {"python":sys.version.split()[0],"protocol":"1"}
    if op == "inspect_paper":
        return paper_excerpt(args["path"], args.get("page", 1), args.get("offset", 0), args.get("chars", 3000))
    if op == "inspect_repo":
        if "url" in args:
            from .github import fetch_repo
            return fetch_repo(args["url"])
        return repository(args["path"])
    if op == "check_env":
        return environment(args["path"])
    if op == "inspect_panel":
        return inspect_panel(args["path"])
    if op == "inspect_regression":
        return inspect_regression(args["path"])
    if op == "prepare_run":
        from .runner import plan
        return {"plan": plan(args["path"], args["image"], args["argv"], args.get("seconds", 60)),
                "status": "requires_manual_authorization"}
    if op == "compare_artifacts":
        return compare_artifacts(args["path"], args.get("atol", 0.0), args.get("rtol", 0.0))
    if op == "compare_results":
        return compare(args["reference"],args["actual"],args.get("atol",0.0),args.get("rtol",0.0))
    raise ValueError("Unknown operation")

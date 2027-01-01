#!/usr/bin/env python3
"""Re-run the analysis from data/ in a scratch folder and compare with data/results.json."""
import json, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W = ROOT / "reproduced"
if W.exists():
    shutil.rmtree(W)
for d in ("analysis", "extract", "figs"):
    (W / d).mkdir(parents=True)
for f in (ROOT / "code").glob("*.py"):
    shutil.copy(f, W / f.name)
for f in (ROOT / "data").iterdir():
    if f.name == "papers.jsonl":
        shutil.copy(f, W / "extract" / f.name)
    else:
        shutil.copy(f, W / "analysis" / f.name)

env = dict(os.environ, MPLBACKEND="Agg")
for script in ("analysis_main.py", "extra_desc.py", "make_figs.py"):
    print("running", script, flush=True)
    subprocess.run([sys.executable, script], cwd=W, env=env, check=True,
                   stdout=subprocess.DEVNULL)

def diffs(a, b, path=""):
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: missing")
            else:
                out += diffs(a[k], b[k], f"{path}/{k}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: length differs")
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                out += diffs(x, y, f"{path}[{i}]")
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        if abs(a - b) > 1e-6 * max(1.0, abs(b)):
            out.append(f"{path}: {a} vs {b}")
    elif a != b:
        out.append(f"{path}: {a!r} vs {b!r}")
    return out

new = json.load(open(W / "analysis" / "results.json"))
ref = json.load(open(ROOT / "data" / "results.json"))
bad = diffs(new, ref)
if bad:
    print(f"{len(bad)} difference(s) beyond tolerance 1e-6 (relative):")
    print("\n".join(bad[:20]))
    sys.exit(1)
print("OK: regenerated results.json matches data/results.json (tolerance 1e-6, relative).")
print("Figures written to", W / "figs")

"""Reproduce the study, verify transcription, and measure seeded-fault detection."""
import csv
import subprocess
import sys
from pathlib import Path
from run import ROOT, OUT, save_csv, simulate
from harness.reference import OPS

# Chosen after inspecting the faults. This is an illustration, not a blind test.
TARGETED = {("ADD",1,1), ("SUB",1,2), ("AND",1,2), ("OR",1,1),
            ("SLT",8,7), ("SLT",0,0)}

# One local edit per variant of the known-good control. Never edit a submission.
FAULTS = [
    ("ADD without carry", "a + b", "a ^ b"),
    ("Reversed SUB", "a - b", "b - a"),
    ("OR instead of AND", "a & b", "a | b"),
    ("XOR instead of OR", "a | b", "a ^ b"),
    ("Unsigned SLT", "$signed(a) < $signed(b)", "a < b"),
    ("Inclusive SLT", "$signed(a) < $signed(b)", "$signed(a) <= $signed(b)"),
]

def check_copies():
    sources = []
    for name in ("S1","S2","S3"):
        stem = ROOT / "submissions" / name
        raw = stem.with_suffix(".txt").read_text().splitlines()
        normalized = [line.removesuffix(chr(92)) for line in raw if line != chr(96)*3]
        src = stem.with_suffix(".v").read_text()
        if normalized != src.splitlines():
            raise ValueError(f"Check transcription for {name}")
        sources.append("".join(src.split()))
    print(f"Distinct source texts after removing whitespace: {len(set(sources))} / 3")

def extra():
    control = (ROOT/"controls/correct.v").read_text()
    out = OUT/"faults"
    out.mkdir(exist_ok=True)
    summary = []
    for i, (label, old, new) in enumerate(FAULTS, 1):
        if control.count(old) != 1:
            raise ValueError("Expected a single mutation point")
        src = out/f"fault{i}.v"
        src.write_text("// Intentional fault: " + label + "\n" +
                       control.split("\n",1)[1].replace(old,new))
        status, rows, log = simulate(src)
        if status != "scored":
            raise RuntimeError(log)
        fails = [v for v in rows if v["status"]!="pass" and v["op"] in OPS[:5]]
        examples = [r for r in rows if r["op"] in OPS[:5] and r["a"]==1 and r["b"]==2]
        if len(examples)!=5 or len(rows)!=2048:
            raise RuntimeError("Unexpected trace length")
        basic = any(r["status"]!="pass" for r in examples)
        failed = fails[0] if fails else {}
        focused = any((r["op"],r["a"],r["b"]) in TARGETED for r in fails)
        summary.append(dict(fault=label, five_tests=int(basic), targeted_six=int(focused), exhaustive=int(bool(fails)),
                            mismatches=len(fails), **failed))
        print(label, "caught by five checks:",basic," mismatches:",len(fails))
    save_csv(out/"summary.csv",summary)

if __name__ == "__main__":
    if sys.argv[1:] != ["--reviewed"]:
        raise SystemExit("Review submissions, then use python experiment.py --reviewed")
    check_copies()
    subprocess.run([sys.executable, str(ROOT/"run.py"), "--reviewed"], check=True)
    extra()

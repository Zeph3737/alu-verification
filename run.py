"""Run the ALU controls, then optionally run reviewed first-response submissions."""
import argparse
import csv
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from harness.reference import OPS, score
from harness.report import render

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"

def save_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def call(args, cwd):
    return subprocess.run(args, cwd=cwd, text=True, capture_output=True,
                          errors="replace", input="", timeout=12)

def inspect_source(raw):
    # Only a sanity check for this small combinational task, not a sandbox.
    code = re.sub(r"/\*.*?\*/|//[^\n]*", " ", raw, flags=re.S)
    return bool(re.search(r"\$(?!(?:signed|unsigned)\b)|\b(?:initial|forever|force|release)\b"
                          r"|[" + chr(96) + r"](?!(?:timescale|default_nettype)\b)", code))

def simulate(source):
    if inspect_source(source.read_text(encoding="utf-8-sig")):
        return "review required", [], "Unsupported directive, system task or procedural construct."
    with tempfile.TemporaryDirectory(prefix="alu4_") as tmp:
        shutil.copyfile(source, Path(tmp) / "dut.v")
        shutil.copyfile(ROOT / "harness" / "drive.v", Path(tmp) / "drive.v")
        log = ""
        for stage, args in [
            ("compile", ["iverilog", "-g2001", "-Wall", "-s", "drive", "-o", "sim.vvp", "drive.v", "dut.v"]),
            ("simulation", ["vvp", "sim.vvp"])
        ]:
            try:
                result = call(args, tmp)
            except subprocess.TimeoutExpired:
                return stage + " timeout", [], log + stage + " timed out"
            log += "$ " + " ".join(args) + "\n" + result.stderr
            if result.returncode:
                return stage + " error", [], log + result.stdout + f"\nExit code: {result.returncode}"
        try:
            rows = score(result.stdout)
        except ValueError:
            return "invalid trace", [], log + "Malformed trace"
        log += "\n".join(s for s in result.stdout.splitlines() if not s.startswith("VECTOR "))
        return "scored", rows, log

def run(out, sid, group, path, model="", date=""):
    state, rows, log = simulate(path)
    (out / (sid + ".log")).write_text(log, encoding="utf-8")
    counts = [sum(r["status"] == "pass" for r in rows if r["op"] == op) for op in OPS]
    if rows:
        save_csv(out / (sid + ".csv"), rows)
        state = "pass" if sum(counts) == 2048 else "fail"
    print(sid, state, (f"{sum(counts[:5])}/1280 active, {sum(counts[5:])}/768 reserved" if rows else log[:320]))
    return dict(id=sid, group=group, state=state, model=model, date=date, counts=counts, rows=rows)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reviewed", action="store_true", help="Include S1.v to S3.v after manual source review")
    args = p.parse_args()
    if any(not shutil.which(name) for name in ["iverilog", "vvp"]):
        raise SystemExit("Add iverilog and vvp to PATH and reopen the terminal.")
    OUT.mkdir(exist_ok=True)
    dest = OUT / ("study" if args.reviewed else "controls")
    with tempfile.TemporaryDirectory(dir=OUT) as temp:
        out = Path(temp)
        controls = [run(out, sid, "control", ROOT / "controls" / (sid + ".v"))
                    for sid in ("correct", "unsigned")]
        if controls[0]["state"] != "pass" or controls[1]["state"] != "fail" or controls[1]["counts"] != [256]*4+[128]+[256]*3:
            raise SystemExit("Control check failed. Stop before interpreting any submissions.")
        runs = controls[:]
        if args.reviewed:
            with (ROOT / "notes/samples.csv").open(encoding="utf-8-sig") as f:
                meta = {r["id"]: r for r in csv.DictReader(f)}
            for sid in ("S1", "S2", "S3"):
                src = ROOT / "submissions" / (sid + ".v")
                if src.is_file():
                    row = meta.get(sid, {})
                    runs.append(run(out, sid, "sample", src, row.get("model") or "unknown", row.get("date") or "unknown"))
            if len(runs) == 2:
                raise SystemExit("No submissions found. Add a reviewed S1.v, S2.v or S3.v in submissions/.")
        summary = []
        for r in runs:
            for i, op in enumerate(OPS):
                summary.append(dict(id=r["id"], group=r["group"], stage=r["state"],
                            operation=op, scope="active" if i<5 else "reserved",
                            passed=r["counts"][i] if r["rows"] else "",
                            failed=256-r["counts"][i] if r["rows"] else ""))
        save_csv(out / "summary.csv", summary)
        versions = [call([tool,"-V"],temp) for tool in ["iverilog","vvp"]]
        (out / "versions.txt").write_text("\n".join((v.stdout or v.stderr).splitlines()[0] for v in versions),encoding="utf-8")
        render(runs, out)
        dest.mkdir(exist_ok=True)
        for item in out.iterdir():
            item.replace(dest / item.name)
        print("Report:",dest / "report.html")

if __name__ == "__main__":
    main()

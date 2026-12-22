"""Build a portable HTML report. No libraries or internet connection required."""
from html import escape

STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f1f5f5;color:#102b3a;font:16px/1.55 system-ui,sans-serif}
main{max-width:980px;margin:36px auto;padding:0 22px}header{background:#102c3d;color:#fff;border-radius:16px;padding:30px}
h1,h2,p{margin:0 0 12px}h1{font-size:clamp(26px,4vw,40px);line-height:1.2;letter-spacing:-1px;margin:10px 0 14px}
header p{color:#d1e4ed;max-width:720px}small{letter-spacing:1.6px;font-weight:700;color:#87e4ce}
section{padding:24px;background:#fff;border:1px solid #dbe4e6;border-radius:16px;margin:16px 0}
h2{font-size:21px}.bar{display:grid;grid-template-columns:60px 1fr 78px;align-items:center;gap:12px;margin:9px 0;font:14px monospace}
.track{height:14px;background:#e2e9eb;border-radius:4px;overflow:hidden}.fill{background:#087b6a;height:100%}
.warn{background:#ba4a21}strong{color:#056657}.note{font-size:14px;color:#425969}
code{font:600 15px monospace}summary{cursor:pointer;color:#075e66;font-weight:650}details{margin-top:15px}
.example{background:#fff4e7;border-left:4px solid #ba4a21;padding:15px;margin:18px 0 0}
@media(max-width:520px){main{padding:0 10px;margin:10px auto}section,header{padding:17px}.bar{gap:6px}}
@media print{body{background:white}section{break-inside:avoid}*{print-color-adjust:exact}}
"""
def render(runs, out):
    samples = [r for r in runs if r['group']=='sample']
    scored = [r for r in samples if r['rows']]
    if not samples:
        title = "Can the tester catch a signed comparison bug?"
        lead = "Calibration only. These two designs have known behavior. No AI submissions have been evaluated."
    else:
        title = "How did the generated ALUs perform?"
        lead = (f"{len(samples)} of 3 planned submissions received. {len(scored)} scored. "
                f"{sum(r['state']=='pass' for r in scored)} passed all active and reserved cases. Controls are excluded.")
    html = [f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Four-bit ALU verification</title><style>{STYLE}</style>
    <main><header><small>DIGITAL DESIGN &nbsp; / &nbsp; 4-BIT ALU</small>
    <h1>{title}</h1><p>{lead}</p></header>"""]
    for r in samples + runs[:2]:
        name = {'correct':'Control A · Correct implementation','unsigned':'Control B · Intentional unsigned comparison'}.get(r['id'],r['id'])
        html.append(f"<section><h2>{name}</h2>")
        if r['group']=='sample':
            html.append(f"<p class='note'>{escape(r['model'])} &nbsp; / &nbsp; {escape(r['date'])}</p>")
        if not r['rows']:
            html.append(f"<p>{escape(r['state'])}. No functional score. See {r['id']}.log.</p></section>")
            continue
        counts = r['counts']
        html.append(f"<p><strong>{sum(counts[:5]):,} / 1,280 active checks passed</strong> &nbsp; · &nbsp; {sum(counts[5:])} / 768 reserved checks passed</p>")
        for i,op in enumerate(['ADD','SUB','AND','OR','SLT']):
            n = counts[i]
            color = '' if n==256 else 'warn'
            html.append(f"<div class='bar'><b>{op}</b><div class='track'><div class='fill {color}' style='width:{100*n/256}%'></div></div><span>{n} / 256</span></div>")
        failures = [x for x in r['rows'] if x['status']!='pass']
        if r['id']=='unsigned':
            html.append("""<div class="example"><b>Why 128 failures?</b> In four bits, <code>1000</code> means −8 when signed and 8 when unsigned. Compared with <code>0111</code> (+7), the correct result is 1. The faulty circuit returns 0. There are eight negative and eight nonnegative values. Both operand orders expose the bug, so 8 × 8 × 2 = 128.</div>""")
        if failures:
            html.append(f"<details><summary>Inspect failures ({len(failures):,} total, showing up to 8)</summary>")
            for v in failures[:8]:
                html.append(f"<p><code>{v['op']} &nbsp; A={v['a']:04b} B={v['b']:04b}</code> &nbsp; Expected {v['expected']}, observed {escape(v['actual'])} ({v['status']}).</p>")
            html.append("</details>")
        html.append("</section>")
    html.append("""<section><h2>Method and limits</h2>
    <p>For every operation, the driver applies all 16 × 16 input pairs to Verilog. Python checks the four output bits independently. Arithmetic wraps modulo 16. SLT compares signed numbers. The remaining three opcodes must return zero.</p>
    <p class="note">Missing, duplicate and unknown outputs fail. Designs that cannot compile receive no functional score. These checks apply to settled outputs in simulation. They do not establish synthesis quality, timing, or correctness across all input histories. A few samples cannot establish a general model ranking.</p></section></main></html>""")
    (out / "report.html").write_text("".join(html),encoding="utf-8")

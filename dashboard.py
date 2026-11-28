"""One-page (A4) result dashboard as a self-contained HTML file."""
import base64
import html
import math
import os

GC = {"A+": "#1e7a4a", "A": "#2f9e5c", "B+": "#7cc47a", "B": "#c3dc6b", "C+": "#f2d25e",
      "C": "#efb24a", "D": "#e88a3e", "F": "#d64545", "ABS": "#9aa3ad"}
ORDER = ["A+", "A", "B+", "B", "C+", "C", "D", "F", "ABS"]


def _logo():
    p = os.path.join(os.path.dirname(__file__), "assets", "logo.png")
    if os.path.exists(p):
        with open(p, "rb") as f:
            return "data:image/png;base64," + base64.b64encode(f.read()).decode()
    return ""


def e(s):
    return html.escape(str(s))


def _hex_rgba(h, a):
    h = h.lstrip("#")
    return f"rgba({int(h[0:2],16)},{int(h[2:4],16)},{int(h[4:6],16)},{a:.3f})"


def donut(passed, grace, failed):
    tot = max(passed + grace + failed, 1)
    r, cx, cy, sw = 62, 80, 80, 26
    circ = 2 * math.pi * r
    out, off = [], 0
    for v, col in ((passed, "#2f9e5c"), (grace, "#e9a23b"), (failed, "#d64545")):
        if v <= 0:
            continue
        ln = circ * v / tot
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="{sw}" '
                   f'stroke-dasharray="{ln:.2f} {circ:.2f}" stroke-dashoffset="{-off:.2f}" '
                   f'transform="rotate(-90 {cx} {cy})"/>')
        off += ln
    pct = (passed + grace) * 100 / tot
    return (f'<svg viewBox="0 0 160 160" width="120" height="120">{"".join(out)}'
            f'<text x="80" y="82" text-anchor="middle" class="dnum">{pct:.1f}%</text>'
            f'<text x="80" y="100" text-anchor="middle" class="dlab">PASS</text></svg>')


def histogram(values, avg):
    if not values:
        return "<div class='empty'>No SGPA data</div>"
    lo = math.floor(min(values) * 2) / 2
    lo = max(0.0, min(lo, 4.0))
    bins = []
    b = lo
    while b < 10:
        bins.append(b)
        b += 0.5
    counts = [sum(1 for v in values if x <= v < x + 0.5 or (x == 9.5 and v == 10)) for x in bins]
    while len(counts) > 1 and counts[-1] == 0:
        counts.pop(); bins.pop()
    W, H, pl, pb, pt = 250, 140, 22, 22, 14
    n = len(bins)
    bw = (W - pl - 6) / n
    mx = max(counts) or 1
    step = 10 if mx <= 40 else 20 if mx <= 100 else 50
    top = math.ceil(mx / step) * step
    sy = lambda c: pt + (H - pt - pb) * (1 - c / top)
    g = []
    for t in range(0, top + 1, step):
        y = sy(t)
        g.append(f'<line x1="{pl}" x2="{W-4}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>'
                 f'<text x="{pl-4}" y="{y+3:.1f}" text-anchor="end" class="ax">{t}</text>')
    for i, (x, c) in enumerate(zip(bins, counts)):
        col = "#d64545" if x < 4 else ("#e9a23b" if x >= 8 else "#147a85")
        x0 = pl + i * bw + 1
        y = sy(c)
        if c:
            g.append(f'<rect x="{x0:.1f}" y="{y:.1f}" width="{bw-2:.1f}" height="{H-pb-y:.1f}" rx="1.5" fill="{col}"/>'
                     f'<text x="{x0+bw/2-1:.1f}" y="{y-3:.1f}" text-anchor="middle" class="val">{c}</text>')
        if x == int(x):
            g.append(f'<text x="{x0-1:.1f}" y="{H-pb+11}" text-anchor="middle" class="ax">{int(x)}</text>')
    ax = pl + (avg - lo) / 0.5 * bw
    g.append(f'<line x1="{ax:.1f}" x2="{ax:.1f}" y1="{pt-6}" y2="{H-pb}" stroke="#14284b" stroke-dasharray="3 2"/>'
             f'<text x="{ax+3:.1f}" y="{pt-2}" class="ax b">Avg {avg:.2f}</text>'
             f'<text x="{(W+pl)/2:.0f}" y="{H}" text-anchor="middle" class="ax">SGPA</text>')
    return f'<svg viewBox="0 0 {W} {H+2}" width="100%">{"".join(g)}</svg>'


def fail_bars(dist):
    if not dist:
        return "<div class='empty'>No failures 🎉</div>"
    ks = list(range(1, max(dist) + 1))
    W, H, pl, pb, pt = 250, 140, 22, 26, 14
    bw = (W - pl - 6) / len(ks)
    mx = max(dist.values())
    step = 5 if mx <= 30 else 10 if mx <= 80 else 25
    top = math.ceil(mx / step) * step
    sy = lambda c: pt + (H - pt - pb) * (1 - c / top)
    g = []
    for t in range(0, top + 1, step):
        y = sy(t)
        g.append(f'<line x1="{pl}" x2="{W-4}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>'
                 f'<text x="{pl-4}" y="{y+3:.1f}" text-anchor="end" class="ax">{t}</text>')
    for i, kk in enumerate(ks):
        c = dist.get(kk, 0)
        x0 = pl + i * bw + bw * 0.18
        w = bw * 0.64
        y = sy(c)
        if c:
            g.append(f'<rect x="{x0:.1f}" y="{y:.1f}" width="{w:.1f}" height="{H-pb-y:.1f}" rx="2" fill="#e0603f"/>'
                     f'<text x="{x0+w/2:.1f}" y="{y-3:.1f}" text-anchor="middle" class="val">{c}</text>')
        g.append(f'<text x="{x0+w/2:.1f}" y="{H-pb+11}" text-anchor="middle" class="ax">{kk}</text>')
    g.append(f'<text x="{(W+pl)/2:.0f}" y="{H}" text-anchor="middle" class="ax">Number of papers failed</text>')
    return f'<svg viewBox="0 0 {W} {H+2}" width="100%">{"".join(g)}</svg>'


def subject_rows(subjects):
    theory = [s for s in subjects if s["kind"] != "P"]
    worst = min(theory, key=lambda s: s["pass_pct"])["col"] if theory else None
    rows = []
    prev = None
    for s in subjects:
        sep = ' class="sep"' if prev == "T" and s["kind"] == "P" else ""
        prev = s["kind"]
        tot = sum(s["dash"].values()) or 1
        stack = "".join(f'<i style="width:{s["dash"][g]*100/tot:.2f}%;background:{GC[g]}"></i>'
                        for g in ORDER if s["dash"][g])
        cells = []
        for g in ORDER:
            v = s["dash"][g]
            share = v / tot
            bg = _hex_rgba("#d64545" if g == "F" else ("#9aa3ad" if g == "ABS" else "#2f9e5c"),
                           0.06 + 0.55 * share) if v else "transparent"
            cells.append(f'<td class="g" style="background:{bg}">{v if v else "–"}</td>')
        pc = s["pass_pct"]
        barc = "#d64545" if s["col"] == worst else ("#14284b" if s["kind"] == "P" else "#147a85")
        rows.append(
            f'<tr{sep}><td class="code">{e(s["code"])}</td>'
            f'<td class="sname">{e(s["name"])}<div class="stack">{stack}</div></td>'
            f'<td class="kind">{s["kind"]}</td>{"".join(cells)}'
            f'<td class="n">{s["appeared"]}</td><td class="n">{s["pass"]}</td>'
            f'<td class="pp"><b>{pc:.1f}%</b><div class="pbar"><i style="width:{pc:.1f}%;background:{barc}"></i></div></td></tr>')
    return "".join(rows)


def top_list(items):
    if not items:
        return "<div class='empty'>No data</div>"
    half = math.ceil(len(items) / 2)
    cols = [items[:half], items[half:]]
    out = []
    for col in cols:
        lis = []
        for it in col:
            cls = {1: "m1", 2: "m2", 3: "m3"}.get(it["rank"], "")
            lis.append(f'<li class="{cls}"><span class="rk">{it["rank"]}</span><span class="nm">{e(it["name"])}</span>'
                       f'<span class="en">{e(it["enroll"])}</span><span class="sv">{it["value"]:.2f}</span></li>')
        out.append(f'<ul>{"".join(lis)}</ul>')
    return f'<div class="toplist">{"".join(out)}</div>'


def branch_card(branches):
    if len(branches) <= 1:
        return ""
    rows = "".join(
        f'<div class="brow"><span class="bn">{e(b["code"])} <small>{e(b["name"])}</small></span>'
        f'<span class="bbar"><i style="width:{b["pass_pct"]:.1f}%;background:{"#d64545" if b["pass_pct"]<50 else "#147a85"}"></i></span>'
        f'<span class="bv"><b>{b["pass_pct"]:.1f}%</b> <small>{b["pass"]}/{b["published"]}</small></span></div>'
        for b in branches)
    return f'<section class="card"><div class="ch"><h3>Branch-wise Result</h3><span>pass / result published</span></div><div class="branches">{rows}</div></section>'


def highlights(an):
    items = []
    if an["top_sgpa"]:
        t = an["top_sgpa"][0]
        items.append(("1", "#e9a23b", f'<b>{e(t["name"])}</b> topped the batch with SGPA <b>{t["value"]:.2f}</b>.'))
    th = [s for s in an["subjects"] if s["kind"] != "P"]
    if th:
        best = max(th, key=lambda s: s["pass_pct"])
        worst = min(th, key=lambda s: s["pass_pct"])
        items.append(("%", "#147a85", f'Best theory result: <b>{e(best["name"])}</b> at <b>{best["pass_pct"]:.1f}%</b>.'))
        items.append(("!", "#d64545", f'Lowest theory result: <b>{e(worst["name"])}</b> at <b>{worst["pass_pct"]:.1f}%</b> ({worst["fail"]} failed).'))
    pr = [s for s in an["subjects"] if s["kind"] == "P"]
    if pr:
        full = sum(1 for s in pr if s["pass_pct"] >= 99.999)
        txt = (f'All <b>{len(pr)} practicals</b> recorded <b>100%</b> pass.' if full == len(pr)
               else f'<b>{full} of {len(pr)}</b> practicals recorded 100% pass.')
        items.append(("P", "#14284b", txt))
    items.append(("G", "#e9a23b", f'<b>{an["grace"]}</b> students passed with grace; <b>{an["fail3plus"]}</b> failed in 3 or more papers.'))
    return "".join(f'<li><span class="hi" style="background:{c}">{i}</span><p>{t}</p></li>' for i, c, t in items)


def build_dashboard(an: dict, meta: dict) -> str:
    top = an["top_sgpa"][0] if an["top_sgpa"] else {"name": "-", "value": 0}
    fail_pct = an["failed"] * 100 / an["appeared"] if an["appeared"] else 0
    n_failed_students = sum(an["fail_dist"].values())
    logo = _logo()
    logo_html = f'<img src="{logo}" alt="logo">' if logo else ""
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Result Analysis – {e(meta['branch_label'])} Sem {e(meta['sem_roman'])}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Lora:wght@500;600;700&display=swap" rel="stylesheet">
<style>
@page{{size:A4;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#e9ecf1;font-family:Inter,Arial,sans-serif;color:#1d2433;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{width:210mm;min-height:297mm;margin:16px auto;background:#fff;padding:9mm 8mm 7mm;box-shadow:0 4px 24px rgba(0,0,0,.12)}}
.hdr{{border-radius:14px;padding:16px 20px;color:#fff;display:flex;gap:16px;align-items:center;
background:linear-gradient(110deg,#121f3d 0%,#1a3a62 55%,#1f5f73 100%)}}
.hdr img{{width:74px;height:74px;border-radius:50%;background:#fff;padding:4px;border:3px solid #e9a23b}}
.hdr .t{{flex:1}}
.hdr .k{{font-size:9px;letter-spacing:1.6px;font-weight:600;opacity:.9}}
.hdr h1{{font-family:Lora,serif;font-size:27px;font-weight:600;margin:3px 0 4px}}
.hdr .s{{font-size:11px;opacity:.9}}
.pills{{display:flex;flex-direction:column;gap:6px}}
.pills span{{border:1px solid rgba(255,255,255,.45);border-radius:20px;padding:3px 12px;font-size:10px;text-align:center;min-width:112px;background:rgba(255,255,255,.08)}}
.pills b{{color:#f5b942}}
.kpis{{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;margin:10px 0}}
.kpi{{border:1px solid #e3e7ee;border-top:4px solid;border-radius:10px;padding:8px 10px}}
.kpi .l{{font-size:8.5px;letter-spacing:1px;font-weight:600;color:#5b6475}}
.kpi .v{{font-family:Lora,serif;font-size:24px;font-weight:600;line-height:1.15}}
.kpi .d{{font-size:8.5px;color:#6b7382;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.card{{border:1px solid #e3e7ee;border-radius:12px;padding:10px 12px;margin-bottom:9px;background:#fff}}
.ch{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:7px}}
.ch h3{{font-size:12.5px;font-weight:700;border-left:4px solid #147a85;padding-left:7px}}
.ch span{{font-size:8.5px;color:#6b7382}}
table.sub{{width:100%;border-collapse:collapse;font-size:9.5px}}
.sub th{{background:#14284b;color:#fff;font-weight:600;padding:5px 3px;font-size:8.5px}}
.sub th:first-child{{border-radius:6px 0 0 6px}} .sub th:last-child{{border-radius:0 6px 6px 0}}
.sub td{{padding:3px 3px;border-bottom:1px solid #eef1f5;text-align:center}}
.sub td.code{{font-weight:600;text-align:left;white-space:nowrap;font-size:9px}}
.sub td.sname{{text-align:left;width:32%}}
.stack{{display:flex;height:4px;border-radius:3px;overflow:hidden;margin-top:2px;background:#eef1f5}}
.stack i{{display:block;height:100%}}
.sub td.kind{{color:#6b7382;font-size:8.5px}}
.sub td.g{{font-weight:600;min-width:22px}}
.sub td.n{{color:#3b4352}}
.sub td.pp{{text-align:left;width:11%}}
.pbar{{height:5px;background:#eef1f5;border-radius:3px;overflow:hidden;margin-top:2px}}
.pbar i{{display:block;height:100%;border-radius:3px}}
tr.sep td{{border-top:2px solid #14284b}}
.legend{{display:flex;gap:10px;flex-wrap:wrap;font-size:8.5px;color:#5b6475;margin-top:6px}}
.legend i{{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:3px;vertical-align:-1px}}
.row3{{display:grid;grid-template-columns:1fr 1.15fr 1fr;gap:9px}}
.row3 .card{{margin-bottom:9px}}
.ov{{display:flex;align-items:center;gap:10px}}
.ovl{{font-size:10px;flex:1;white-space:nowrap}}
.ovl div{{display:flex;justify-content:space-between;align-items:center;padding:3px 0}}
.ovl i{{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px}}
.ovl .tot{{border-top:1px solid #e3e7ee;margin-top:3px;padding-top:5px}}
svg .dnum{{font-family:Lora,serif;font-size:22px;font-weight:600;fill:#14284b}}
svg .dlab{{font-size:8px;letter-spacing:2px;fill:#6b7382}}
svg .grid{{stroke:#eef1f5}} svg .ax{{font-size:7.5px;fill:#6b7382}} svg .ax.b{{font-weight:700;fill:#14284b}}
svg .val{{font-size:7.5px;fill:#1d2433;font-weight:600}}
.row2{{display:grid;grid-template-columns:1.7fr 1fr;gap:9px}}
.toplist{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
.toplist ul{{list-style:none}}
.toplist li{{display:flex;align-items:center;gap:6px;font-size:9.5px;padding:3px 5px;border-bottom:1px solid #f0f2f6}}
.toplist li.m1,.toplist li.m2,.toplist li.m3{{background:#fbf6ea}}
.rk{{width:17px;height:17px;border-radius:50%;background:#e6eaf0;font-size:8.5px;font-weight:700;display:flex;align-items:center;justify-content:center;flex:none}}
.m1 .rk{{background:#e9a23b;color:#fff}} .m2 .rk{{background:#9aa3ad;color:#fff}} .m3 .rk{{background:#c07a45;color:#fff}}
.nm{{flex:1;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.en{{color:#6b7382;font-size:8.5px}}
.sv{{font-weight:700;color:#147a85;width:30px;text-align:right}}
.hl{{list-style:none}}
.hl li{{display:flex;gap:8px;align-items:flex-start;margin-bottom:8px;font-size:9.8px;line-height:1.35}}
.hi{{width:21px;height:21px;border-radius:6px;color:#fff;font-weight:700;font-size:10px;display:flex;align-items:center;justify-content:center;flex:none}}
.branches .brow{{display:flex;align-items:center;gap:8px;font-size:9.5px;padding:3px 0}}
.bn{{width:150px;font-weight:600}} .bn small{{color:#6b7382;font-weight:400}}
.bbar{{flex:1;height:8px;background:#eef1f5;border-radius:4px;overflow:hidden}} .bbar i{{display:block;height:100%}}
.bv{{width:90px;text-align:right}} .bv small{{color:#6b7382}}
.sign{{display:grid;grid-template-columns:repeat(3,1fr);gap:40px;margin:30px 10px 8px;text-align:center;font-size:10px}}
.sign div{{border-top:1px solid #1d2433;padding-top:5px;font-weight:700}} .sign small{{display:block;font-weight:400;color:#6b7382}}
.foot{{display:flex;justify-content:space-between;font-size:8px;color:#6b7382;border-top:1px solid #e3e7ee;padding-top:5px}}
.empty{{font-size:10px;color:#6b7382;padding:30px 0;text-align:center}}
.pbtn{{position:fixed;right:18px;bottom:18px;background:#14284b;color:#fff;border:0;border-radius:24px;padding:11px 18px;font:600 13px Inter,Arial;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.25)}}
@media print{{body{{background:#fff}} .page{{margin:0;box-shadow:none;min-height:0;zoom:var(--fit,1)}} .pbtn{{display:none}} .card,.kpi,tr{{break-inside:avoid}}}}
@media screen and (max-width:820px){{.page{{transform-origin:top left}}}}
</style></head><body>
<button class="pbtn" onclick="window.print()">⬇ Save as PDF</button>
<div class="page">
<header class="hdr">{logo_html}<div class="t"><div class="k">{e(meta['college'].upper())}</div>
<h1>Result Analysis Report</h1>
<div class="s">{e(meta['department'])} &nbsp;·&nbsp; {e(meta['program'])} {e(meta['sem_roman'])} Semester &nbsp;·&nbsp; RGPV, Bhopal</div></div>
<div class="pills"><span>Batch <b>{e(meta['batch'])}</b></span><span>Semester <b>{e(meta['sem_roman'])}</b></span><span>Students <b>{an['total']}</b></span></div></header>

<div class="kpis">
<div class="kpi" style="border-top-color:#14284b"><div class="l">APPEARED</div><div class="v" style="color:#14284b">{an['appeared']}</div><div class="d">{'Result published' if not an['not_published'] else f"{an['not_published']} not published"}</div></div>
<div class="kpi" style="border-top-color:#2f9e5c"><div class="l">PASSED</div><div class="v" style="color:#2f9e5c">{an['passed']}</div><div class="d">incl. {an['grace']} with grace</div></div>
<div class="kpi" style="border-top-color:#147a85"><div class="l">PASS %</div><div class="v" style="color:#147a85">{an['pass_pct']:.1f}%</div><div class="d">Cleared all papers</div></div>
<div class="kpi" style="border-top-color:#d64545"><div class="l">FAILED</div><div class="v" style="color:#d64545">{an['failed']}</div><div class="d">{fail_pct:.1f}% of appeared</div></div>
<div class="kpi" style="border-top-color:#6a4bc4"><div class="l">AVG SGPA</div><div class="v" style="color:#6a4bc4">{an['avg_sgpa']:.2f}</div><div class="d">Batch mean</div></div>
<div class="kpi" style="border-top-color:#e9a23b"><div class="l">TOP SGPA</div><div class="v" style="color:#d08a1e">{top['value']:.2f}</div><div class="d">{e(top['name'])}</div></div>
</div>

<section class="card"><div class="ch"><h3>Subject-wise Result &amp; Grade Distribution</h3><span>Cells shaded by share of students · T = Theory, P = Practical · Grace grades counted in C / D</span></div>
<table class="sub"><thead><tr><th>Code</th><th style="text-align:left">Subject</th><th></th>{''.join(f'<th>{g}</th>' for g in ORDER)}<th>App.</th><th>Pass</th><th>Pass %</th></tr></thead>
<tbody>{subject_rows(an['subjects'])}</tbody></table>
<div class="legend">{''.join(f'<span><i style="background:{GC[g]}"></i>{"Absent" if g=="ABS" else g}</span>' for g in ORDER)}<span style="margin-left:auto"><i style="background:#d64545"></i>Lowest theory pass %</span></div></section>

<div class="row3">
<section class="card"><div class="ch"><h3>Overall Result</h3></div><div class="ov">{donut(an['passed']-an['grace'], an['grace'], an['failed'])}
<div class="ovl"><div><span><i style="background:#2f9e5c"></i>Passed</span><b>{an['passed']-an['grace']}</b></div>
<div><span><i style="background:#e9a23b"></i>With grace</span><b>{an['grace']}</b></div>
<div><span><i style="background:#d64545"></i>Failed</span><b>{an['failed']}</b></div>
<div class="tot"><span>Total</span><b>{an['appeared']}</b></div></div></div></section>
<section class="card"><div class="ch"><h3>SGPA Distribution</h3><span>bands of 0.5</span></div>{histogram(an['sgpa_values'], an['avg_sgpa'])}</section>
<section class="card"><div class="ch"><h3>Failed Students</h3><span>{n_failed_students} students</span></div>{fail_bars(an['fail_dist'])}</section>
</div>

{branch_card(an['branches'])}

<div class="row2">
<section class="card"><div class="ch"><h3>Top 10 Ranks by SGPA</h3><span>equal SGPA shares a rank</span></div>{top_list(an['top_sgpa'])}</section>
<section class="card"><div class="ch"><h3>Highlights</h3></div><ul class="hl">{highlights(an)}</ul></section>
</div>

<div class="sign"><div>Class Coordinator<small>Prepared by</small></div><div>Head of Department<small>{e(meta['dept_short'])}</small></div><div>Principal<small>GGITS, Jabalpur</small></div></div>
<div class="foot"><span>Source: RGPV result, {e(meta['program'])} {e(meta['branch_label'])}, Batch {e(meta['batch'])}, Semester {e(meta['sem_roman'])}</span><span>Date: ____________</span></div>
</div>
<script>
function fit(){{var p=document.querySelector('.page');p.style.zoom='';var h=p.scrollHeight,max=1085;
document.documentElement.style.setProperty('--fit',h>max?(max/h).toFixed(3):1);}}
window.addEventListener('load',fit);window.addEventListener('beforeprint',fit);
</script></body></html>"""

import json, datetime as dt
d = json.load(open("data/contributions.json"))
PAL = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
CELL, GAP, X0, Y0 = 13, 3, 30, 48
days = d["days"]; first = dt.date.fromisoformat(days[0]["date"])
off = (first.weekday() + 1) % 7               # Sunday-first columns
W = X0 + 53 * (CELL + GAP) + 14; H = 230
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="GitHub contribution heatmap for {d["user"]}"><style>text{{font-family:ui-monospace,Menlo,Consolas,monospace;fill:#8b949e;font-size:11px}}.c{{opacity:0;transform:translateY(-8px);animation:in .5s ease-out forwards}}@keyframes in{{to{{opacity:1;transform:none}}}}@media (prefers-reduced-motion:reduce){{.c{{animation:none;opacity:1;transform:none}}}}</style><rect width="100%" height="100%" rx="14" fill="#0d1117"/>']
o.append(f'<text x="{X0}" y="26" style="fill:#c9d1d9;font-size:13px">{d["total"]} contributions in the last year</text>')
last_m = None
for i, x in enumerate(days):
    n = i + off; wk, wd = divmod(n, 7); dd = dt.date.fromisoformat(x["date"])
    cx, cy = X0 + wk * (CELL + GAP), Y0 + 14 + wd * (CELL + GAP)
    if dd.month != last_m and wd < 4 and cx > X0 + 25:
        o.append(f'<text x="{cx}" y="{Y0+6}">{dd.strftime("%b")}</text>'); last_m = dd.month
    o.append(f'<rect class="c" x="{cx}" y="{cy}" width="{CELL}" height="{CELL}" rx="3" fill="{PAL[min(x["level"],4)]}" style="animation-delay:{(wk+wd)*0.025:.2f}s"><title>{x["date"]}: {x["count"]}</title></rect>')
ly = H - 22
o.append(f'<text x="{X0}" y="{ly+10}">Current streak {d["current_streak"]} days, longest {d["longest_streak"]} days</text><text x="{W-210}" y="{ly+10}">Less</text>')
for k, c in enumerate(PAL): o.append(f'<rect x="{W-180+k*17}" y="{ly}" width="13" height="13" rx="3" fill="{c}"/>')
o.append(f'<text x="{W-90}" y="{ly+10}">More</text></svg>')
open("contrib-heatmap.svg", "w").write("".join(o))

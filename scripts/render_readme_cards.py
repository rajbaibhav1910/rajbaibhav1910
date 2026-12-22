#!/usr/bin/env python3
"""
Render animated profile card SVGs into cards/ for rajbaibhav1910.

Every card is a standalone SVG shown through <img> on GitHub, so it uses only
what GitHub allows: inline CSS animations, SMIL, and subset WOFF fonts embedded
as base64 data URIs (no <script>, no external requests). Every animation has a
prefers-reduced-motion fallback, and row spacing is baked into the SVGs.

Live activity metrics are computed from data/contributions.json (produced by
scripts/fetch_contributions.py). No invented numbers, no token required.

Run daily by .github/workflows/update-profile-art.yml.
"""
import argparse
import base64
import datetime as dt
import json
import os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DATA = os.path.join(ROOT, "data", "contributions.json")
OUT = os.path.join(ROOT, "cards")
FONTS = os.path.join(ROOT, "fonts")

# ---- Palette (matched to existing raj-ascii.svg, info-card.svg, heatmap) ----
BG = "#0d1117"
BG_ELEV = "#121821"
BG_SUBTLE = "#161b22"
BORDER = "#262c36"
BORDER_DASH = "#30363d"
RULE = "#1f2630"
INK = "#f0f6fc"
INK_BODY = "#c9d1d9"
MUTED = "#8b949e"
FAINT = "#484f58"

AMBER = "#ff8a3d"    # Primary identity / Cloud / Chaos-Engineering-Simulator
TEAL = "#5fd0b0"     # DevOps / SmartGram-Pro / Peak month
BLUE = "#58a6ff"     # TypeScript / VeriWrite
TS_BLUE = "#3178c6"  # GitHub language color for TypeScript
PY_BLUE = "#3572a5"  # GitHub language color for Python
GREEN = "#39d353"    # Activity / CI status (matches contrib-heatmap.svg)
GREEN_MID = "#26a641"
RED = "#ff5f56"      # Chaos fault state flash
SLATE = "#a3b3c2"    # SakshyaVerify (coming soon, subtle neutral)

W = 880
GAP = 12
BOTTOM = 12
TILE_W = W / 3 - 8  # 285.333px; three cards + two 12px gaps = 880px

SANS = "Geist, system-ui, -apple-system, sans-serif"
MONO = "'Geist Mono', ui-monospace, SFMono-Regular, Menlo, monospace"

FONT_FILES = {
    "sans": ("Geist", "normal", 400, "geist-400.woff"),
    "sans-b": ("Geist", "normal", 600, "geist-600.woff"),
    "mono": ("Geist Mono", "normal", 400, "geistmono-400.woff"),
}

BASE_CSS = """
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes drawx{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes drawline{from{stroke-dashoffset:900}to{stroke-dashoffset:0}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.28}}
@keyframes blink{0%,48%{opacity:1}50%,100%{opacity:0}}
@keyframes nudgeup{0%,100%{transform:none}50%{transform:translate(2.5px,-2.5px)}}
@keyframes sheen{0%{transform:translateX(-300px) skewX(-20deg)}22%,100%{transform:translateX(460px) skewX(-20deg)}}
@keyframes scanslow{0%{transform:translateX(-180px)}100%{transform:translateX(940px)}}
@keyframes flow{from{stroke-dashoffset:18}to{stroke-dashoffset:0}}
@keyframes ants{from{stroke-dashoffset:22}to{stroke-dashoffset:0}}
@keyframes spin{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
@keyframes ping{0%{transform:scale(.45);opacity:.9}100%{transform:scale(2.5);opacity:0}}
@keyframes pop{0%{transform:scale(0);opacity:0}70%{transform:scale(1.25);opacity:1}100%{transform:scale(1);opacity:1}}
@keyframes dotwave{0%,60%,100%{opacity:.28;transform:none}30%{opacity:1;transform:translateY(-2px)}}
@keyframes beam{0%{transform:translateX(-120px);opacity:0}15%{opacity:1}85%{opacity:1}100%{transform:translateX(320px);opacity:0}}
@keyframes pipbar{0%{transform:scaleX(0);opacity:.4}12%{opacity:1}48%{transform:scaleX(1);opacity:1}78%{transform:scaleX(1);opacity:.2}100%{transform:scaleX(0);opacity:0}}
@keyframes stage1{0%,28%{opacity:1}36%,92%{opacity:.45}100%{opacity:1}}
@keyframes stage2{0%,22%{opacity:.45}30%,58%{opacity:1}66%,100%{opacity:.45}}
@keyframes stage3{0%,54%{opacity:.45}62%,92%{opacity:1}100%{opacity:.45}}
@keyframes status1{0%,28%{opacity:1}31%,100%{opacity:0}}
@keyframes status2{0%,30%{opacity:0}33%,60%{opacity:1}63%,100%{opacity:0}}
@keyframes status3{0%,62%{opacity:0}65%,95%{opacity:1}98%,100%{opacity:0}}
@keyframes gridbreathe{0%,100%{opacity:.18}50%{opacity:.68}}
@keyframes fault{0%,42%,78%,100%{fill:#39d353}50%,64%{fill:#ff5f56}68%,74%{fill:#ff8a3d}}
@keyframes faultlink{0%,42%,78%,100%{stroke:#5fd0b0;opacity:.75}50%,68%{stroke:#ff5f56;opacity:.25}}
@keyframes scanline{0%{transform:translateX(-10px);opacity:0}15%{opacity:.95}85%{opacity:.95}100%{transform:translateX(68px);opacity:0}}
.r{opacity:0;animation:rise .75s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box}
.f{opacity:0;animation:fade .8s ease-out both}
.g{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .75s cubic-bezier(.2,.7,.2,1) both}
.dx{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:drawx .85s cubic-bezier(.2,.7,.2,1) both}
.dl{stroke-dasharray:900;stroke-dashoffset:900;animation:drawline 1.35s cubic-bezier(.25,.7,.25,1) both}
.live{animation:pulse 2s ease-in-out infinite}
.cur{animation:blink 1.05s steps(1) infinite}
.nu{transform-box:fill-box;animation:nudgeup 2s ease-in-out infinite}
.sh{animation:sheen 6.5s ease-in-out infinite}
.scan{animation:scanslow 9s linear infinite}
.fl{stroke-dasharray:4 5;animation:flow 1.3s linear infinite}
.ants{animation:ants 2.2s linear infinite}
.sp{transform-box:fill-box;transform-origin:center;animation:spin 4.5s linear infinite}
.pg{transform-box:fill-box;transform-origin:center;animation:ping 2.2s ease-out infinite}
.pp{transform-box:fill-box;transform-origin:center;opacity:0;animation:pop .4s ease-out both}
.dw{transform-box:fill-box;animation:dotwave 1.5s ease-in-out infinite}
.bm{animation:beam 4.5s ease-in-out infinite}
.pb{transform-box:fill-box;transform-origin:left;animation:pipbar 6s ease-in-out infinite}
.st1{animation:stage1 6s ease-in-out infinite}
.st2{animation:stage2 6s ease-in-out infinite}
.st3{animation:stage3 6s ease-in-out infinite}
.smsg1{animation:status1 6s linear infinite}
.smsg2{animation:status2 6s linear infinite}
.smsg3{animation:status3 6s linear infinite}
.gb{animation:gridbreathe 3.8s ease-in-out infinite}
.flt{animation:fault 4.2s ease-in-out infinite}
.fltl{animation:faultlink 4.2s ease-in-out infinite}
.scl{animation:scanline 3.2s ease-in-out infinite}
.static-count{display:none}
@media (prefers-reduced-motion: reduce){
  .r,.f,.g,.dx,.dl,.live,.cur,.nu,.fl,.ants,.sp,.pg,.pp,.dw,.bm,.pb,.st1,.st2,.st3,.gb,.flt,.fltl,.scl{
    animation:none!important;opacity:1!important;transform:none!important;stroke-dashoffset:0!important
  }
  .sh,.scan,.pkt,.pg,.bm,.scl,.smsg1,.smsg2,.anim-count{display:none!important}
  .smsg3{animation:none!important;opacity:1!important;display:inline!important}
  .static-count{display:inline!important}
}
"""

_FONT_CACHE = {}


def font_face(keys):
    out = []
    for k in keys:
        if k not in _FONT_CACHE:
            fam, style, weight, fn = FONT_FILES[k]
            with open(os.path.join(FONTS, fn), "rb") as fp:
                b64 = base64.b64encode(fp.read()).decode("ascii")
            _FONT_CACHE[k] = (
                f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};"
                f"src:url(data:font/woff;base64,{b64}) format('woff')}}"
            )
        out.append(_FONT_CACHE[k])
    return "".join(out)


def svg_wrap(w, h, body, fonts, label, left=0, right=0, bottom=BOTTOM):
    if left:
        body = f'<g transform="translate({left:.3f} 0)">{body}</g>'
    total_w = w + left + right
    total_h = h + bottom
    css = font_face(fonts) + BASE_CSS
    if os.environ.get("STATIC") == "1":
        css += (
            ".r,.f,.g,.dx,.dl,.live,.cur,.nu,.fl,.ants,.sp,.pg,.pp,.dw,.bm,.pb,.st1,.st2,.st3,.gb,.flt,.fltl,.scl{"
            "animation:none!important;opacity:1!important;transform:none!important;stroke-dashoffset:0!important}"
            ".sh,.scan,.pkt,.pg,.bm,.scl,.smsg1,.smsg2,.anim-count{display:none!important}"
            ".smsg3{animation:none!important;opacity:1!important;display:inline!important}"
            ".static-count{display:inline!important}"
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w:.3f}" height="{total_h}" '
        f'viewBox="0 0 {total_w:.3f} {total_h}" role="img" aria-label="{escape(label)}">'
        f"<title>{escape(label)}</title><style>{css}</style>{body}</svg>"
    )


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as fp:
        fp.write(content)
    size_bytes = len(content.encode("utf-8"))
    print(f"wrote cards/{name} ({size_bytes / 1024:.1f} KB)")
    if size_bytes > 150 * 1024:
        raise ValueError(f"cards/{name} exceeds 150 KB ({size_bytes} bytes)")


def d(sec):
    return f'style="animation-delay:{sec:.2f}s"'


def count_up(val, x, y, attrs, begin=0.25, dur=1.05, frames=16, suffix_svg=""):
    """SMIL integer count-up that works inside GitHub <img>, with reduced-motion static fallback."""
    static = f'<text class="static-count" x="{x}" y="{y}" {attrs}>{val:,}{suffix_svg}</text>'
    if os.environ.get("STATIC") == "1" or val == 0:
        return f'<text x="{x}" y="{y}" {attrs}>{val:,}{suffix_svg}</text>'
    steps = []
    seen = set()
    for i in range(frames + 1):
        eased = 1 - (1 - i / frames) ** 3
        cur = val if i == frames else round(val * eased)
        # Keep strictly monotonic frames without spamming duplicate values
        if cur in seen and i < frames:
            continue
        seen.add(cur)
        on = begin + dur * i / frames
        next_on = begin + dur * (i + 1) / frames
        off = "" if i == frames else f'<set attributeName="opacity" to="0" begin="{next_on:.3f}s"/>'
        steps.append(
            f'<text x="{x}" y="{y}" {attrs} opacity="0">{cur:,}{suffix_svg}'
            f'<set attributeName="opacity" to="1" begin="{on:.3f}s"/>{off}</text>'
        )
    return f'<g class="anim-count">{"".join(steps)}</g>{static}'


def mono_chip_row(items, x0, y0, max_w, font_size=11.5, pad_x=10, h=24, gap_x=7, gap_y=7,
                  bg=BG_SUBTLE, border=BORDER, fg=INK_BODY, delay=0.5):
    """Render wrapped monospace pills without overlap using conservative char advance."""
    char_w = font_size * 0.62
    x, y = x0, y0
    parts = []
    for i, label in enumerate(items):
        cw = round(len(label) * char_w + pad_x * 2, 1)
        if x > x0 and x + cw > x0 + max_w:
            x = x0
            y += h + gap_y
        parts.append(
            f'<g class="f" {d(delay + i * 0.06)}>'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{h}" rx="6" '
            f'fill="{bg}" stroke="{border}" stroke-width="1"/>'
            f'<text x="{x + cw / 2:.1f}" y="{y + h * 0.67:.1f}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="{font_size}" fill="{fg}">{escape(label)}</text>'
            f"</g>"
        )
        x += cw + gap_x
    return "".join(parts)


# ---- 1 · Hero Card (Live Infrastructure Console) -----------------------------
def hero():
    h = 344
    tools = ["AWS", "Docker", "Terraform", "Python", "GitHub Actions", "Linux"]

    # Breathing telemetry dot matrix behind the pipeline console
    dots = []
    for row in range(10):
        for col in range(12):
            cx = 524 + col * 30
            cy = 28 + row * 32
            if cx < W - 20:
                if (row * 3 + col * 5) % 7 == 0:
                    delay = ((row + col) * 0.37) % 3.5
                    dots.append(
                        f'<circle class="gb" style="animation-delay:{delay:.2f}s" '
                        f'cx="{cx}" cy="{cy}" r="1.4" fill="{TEAL}"/>'
                    )
                else:
                    dots.append(f'<circle cx="{cx}" cy="{cy}" r="1" fill="{FAINT}" opacity="0.35"/>')

    px, py, pw, ph = 566, 40, 272, 264
    nodes = [
        ("01", "SOURCE", "Python  ·  TS  ·  YAML", AMBER, "st1", 0.32),
        ("02", "CI / CD", "GitHub Actions", TEAL, "st2", 0.46),
        ("03", "RUNTIME", "Docker  ·  AWS  ·  Terraform", GREEN, "st3", 0.60),
    ]
    node_svg = []
    nx, nw, nh = px + 18, pw - 36, 52
    for idx, (num, title, sub, acc, st_cls, delay) in enumerate(nodes):
        ny = py + 48 + idx * 66
        extra_icon = ""
        if idx == 1:
            # Tiny spinning build gear/crosshair on CI/CD stage + animated progress bar
            gx, gy = nx + nw - 19, ny + 26
            extra_icon = (
                f'<g transform="translate({gx} {gy})">'
                f'<g class="sp">'
                f'<circle r="6.5" fill="none" stroke="{TEAL}" stroke-width="1.3" stroke-dasharray="2.4 2.6"/>'
                f'<circle r="2.2" fill="{TEAL}"/>'
                f'</g></g>'
                f'<rect x="{nx + 16}" y="{ny + nh - 5}" width="{nw - 48}" height="2" rx="1" fill="{RULE}"/>'
                f'<rect class="pb" x="{nx + 16}" y="{ny + nh - 5}" width="{nw - 48}" height="2" rx="1" fill="{TEAL}"/>'
            )
        elif idx == 2:
            # Expanding sonar heartbeat ring on runtime node
            rx, ry = nx + nw - 19, ny + 26
            extra_icon = (
                f'<circle class="pg" cx="{rx}" cy="{ry}" r="4.5" fill="none" stroke="{GREEN}" stroke-width="1.2"/>'
                f'<circle cx="{rx}" cy="{ry}" r="3.4" fill="{GREEN}"/>'
            )
        node_svg.append(
            f'<g class="r" {d(delay)}>'
            f'<g class="{st_cls}">'
            f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="8" '
            f'fill="{BG}" stroke="{BORDER}" stroke-width="1"/>'
            f'<rect x="{nx}" y="{ny + 11}" width="3" height="{nh - 22}" rx="1.5" fill="{acc}"/>'
            f'<text x="{nx + 16}" y="{ny + 22}" font-family="{MONO}" font-size="11" '
            f'letter-spacing="1" fill="{MUTED}">{escape(num)}  {escape(title)}</text>'
            f'<text x="{nx + 16}" y="{ny + 40}" font-family="{MONO}" font-size="11.5" '
            f'fill="{INK}">{escape(sub)}</text>'
            f'{extra_icon}'
            f"</g></g>"
        )
        if idx < len(nodes) - 1:
            lx = nx + nw / 2
            y1 = ny + nh
            y2 = ny + 66
            node_svg.append(
                f'<line class="fl" x1="{lx}" y1="{y1}" x2="{lx}" y2="{y2}" '
                f'stroke="{FAINT}" stroke-width="1.3"/>'
                f'<circle class="pkt" cx="{lx}" cy="{y1}" r="2.6" fill="{acc}">'
                f'<animate attributeName="cy" values="{y1};{y2};{y2}" keyTimes="0;0.35;1" dur="6s" '
                f'begin="{1.5 + idx * 1.9:.2f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.08;0.28;0.35;1" dur="6s" '
                f'begin="{1.5 + idx * 1.9:.2f}s" repeatCount="indefinite"/>'
                f"</circle>"
            )

    body = f"""
<defs>
  <clipPath id="hero-clip"><rect width="{W}" height="{h}" rx="14"/></clipPath>
  <radialGradient id="amber-glow" cx="12%" cy="18%" r="55%">
    <stop offset="0" stop-color="{AMBER}" stop-opacity="0.13"/>
    <stop offset="1" stop-color="{BG}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="teal-glow" cx="88%" cy="82%" r="48%">
    <stop offset="0" stop-color="{TEAL}" stop-opacity="0.10"/>
    <stop offset="1" stop-color="{BG}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="scan-grad" x1="0" x2="1">
    <stop offset="0" stop-color="{AMBER}" stop-opacity="0"/>
    <stop offset=".5" stop-color="{TEAL}" stop-opacity="0.06"/>
    <stop offset="1" stop-color="{AMBER}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="name-shine" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="540" y2="0">
    <stop offset="0" stop-color="{INK}"/>
    <stop offset=".40" stop-color="{INK}"/>
    <stop offset=".50" stop-color="{AMBER}"/>
    <stop offset=".60" stop-color="{INK}"/>
    <stop offset="1" stop-color="{INK}"/>
    <animateTransform attributeName="gradientTransform" type="translate"
      values="-520 0;560 0;560 0" keyTimes="0;.42;1" dur="7s" begin="1.4s" repeatCount="indefinite"/>
  </linearGradient>
</defs>
<g clip-path="url(#hero-clip)">
  <rect width="{W}" height="{h}" fill="{BG}"/>
  <rect width="{W}" height="{h}" fill="url(#amber-glow)"/>
  <rect width="{W}" height="{h}" fill="url(#teal-glow)"/>
  {''.join(dots)}
  <rect class="scan" x="0" y="0" width="160" height="{h}" fill="url(#scan-grad)"/>
  <rect x="0" y="0" width="{W}" height="3" fill="{AMBER}" opacity="0.85"/>
  <rect class="bm" x="0" y="0" width="140" height="3" fill="{TEAL}"/>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="14" fill="none" stroke="{BORDER}" stroke-width="1"/>

<g class="f" {d(0.05)}>
  <rect class="live" x="44" y="50" width="8" height="8" rx="2" fill="{AMBER}"/>
  <text x="61" y="58.5" font-family="{MONO}" font-size="12.5" letter-spacing="1.1" fill="{MUTED}">B.TECH CSE AT LPU  ·  CLOUD &amp; DEVOPS</text>
</g>

<text class="r" {d(0.15)} x="42" y="144" font-family="{SANS}" font-weight="600" font-size="72" letter-spacing="-2.4" fill="{INK}">Raj <tspan fill="url(#name-shine)">Baibhav</tspan></text>

<g class="r" {d(0.32)}>
  <text x="44" y="188" font-family="{SANS}" font-size="18.5" fill="{INK_BODY}">Building cloud-native web apps, resilience</text>
  <text x="44" y="216" font-family="{SANS}" font-size="18.5" fill="{INK_BODY}">simulators, and CI/CD pipelines on AWS.</text>
</g>

{mono_chip_row(tools, 44, 246, 488, font_size=11.5, pad_x=10, h=25, gap_x=7, gap_y=7, delay=0.45)}

<g class="f" {d(0.75)}>
  <text x="44" y="310" font-family="{MONO}" font-size="12.5" fill="{MUTED}">github.com/rajbaibhav1910<tspan class="cur" fill="{AMBER}">_</tspan></text>
  <text class="nu" x="260" y="310" font-family="{MONO}" font-size="13" fill="{AMBER}">&#8599;</text>
</g>

<g class="f" {d(0.25)}>
  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" fill="{BG_ELEV}" stroke="{BORDER}" stroke-width="1"/>
  <rect x="{px}" y="{py}" width="{pw}" height="32" rx="12" fill="{BG_SUBTLE}"/>
  <rect x="{px}" y="{py + 20}" width="{pw}" height="12" fill="{BG_SUBTLE}"/>
  <line x1="{px}" y1="{py + 32}" x2="{px + pw}" y2="{py + 32}" stroke="{BORDER}" stroke-width="1"/>
  <circle cx="{px + 18}" cy="{py + 16}" r="4.5" fill="#ff5f56"/>
  <circle cx="{px + 33}" cy="{py + 16}" r="4.5" fill="#ffbd2e"/>
  <circle cx="{px + 48}" cy="{py + 16}" r="4.5" fill="#27c93f"/>
  <text x="{px + pw / 2 + 12}" y="{py + 20}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}">workflow.yml</text>
  {''.join(node_svg)}
  <g class="f" {d(0.85)}>
    <circle class="live" cx="{px + 24}" cy="{py + ph - 17}" r="3.5" fill="{GREEN}"/>
    <text class="smsg1" x="{px + 36}" y="{py + ph - 13}" font-family="{MONO}" font-size="11" fill="{AMBER}">stage 1: source push</text>
    <text class="smsg2" x="{px + 36}" y="{py + ph - 13}" font-family="{MONO}" font-size="11" fill="{TEAL}">stage 2: build + test</text>
    <text class="smsg3" x="{px + 36}" y="{py + ph - 13}" font-family="{MONO}" font-size="11" fill="{GREEN}">build  ·  test  ·  deploy</text>
  </g>
</g>
"""
    write(
        "hero.svg",
        svg_wrap(
            W,
            h,
            body,
            ["sans", "sans-b", "mono"],
            "Raj Baibhav. B.Tech CSE at LPU, Cloud and DevOps. Building cloud-native web apps, resilience simulators, and CI/CD pipelines on AWS.",
        ),
    )


# ---- 2 · Section Titles (animated draw-in + blinking cursor) -----------------
def section_title(slug, heading, cmd, accent, theme):
    h = 52
    if theme == "dark":
        fg = INK
        muted = MUTED
        rule = "#262c36"
    else:
        fg = "#1f2328"
        muted = "#59636e"
        rule = "#d1d9e0"
    body = f"""
<g class="r" {d(0.08)}>
  <rect class="live" x="2" y="18" width="7" height="7" rx="2" fill="{accent}"/>
  <text x="18" y="27" font-family="{SANS}" font-weight="600" font-size="22" letter-spacing="-0.4" fill="{fg}">{escape(heading)}</text>
  <text x="{W - 2}" y="25" text-anchor="end" font-family="{MONO}" font-size="12" fill="{muted}">{escape(cmd)}<tspan class="cur" fill="{accent}">_</tspan></text>
  <rect class="dx" {d(0.18)} x="2" y="39" width="{W - 4}" height="1" fill="{rule}"/>
  <rect class="dx" {d(0.28)} x="2" y="39" width="72" height="1.5" fill="{accent}"/>
</g>
"""
    write(
        f"title-{slug}-{theme}.svg",
        svg_wrap(W, h, body, ["sans-b", "mono"], f"{heading} ({cmd})", bottom=0),
    )


# ---- 3 · Monthly Activity Card (count-up + sparkline + peak beacon) ----------
def activity(data):
    h = 320
    days = data["days"]
    total = int(data.get("total", sum(x["count"] for x in days)))
    cur_streak = int(data.get("current_streak", 0))
    long_streak = int(data.get("longest_streak", 0))
    active_days = sum(1 for x in days if x["count"] > 0)
    total_days = len(days)
    best_day = max(days, key=lambda x: x["count"]) if days else {"date": "", "count": 0}
    best_date_lbl = (
        dt.date.fromisoformat(best_day["date"]).strftime("%b %d")
        if best_day.get("date") and best_day["count"] > 0
        else "none yet"
    )

    monthly_map = {}
    for x in days:
        key = x["date"][:7]
        monthly_map[key] = monthly_map.get(key, 0) + x["count"]
    monthly = [{"month": k, "total": v} for k, v in sorted(monthly_map.items())][-12:]

    max_val = max((m["total"] for m in monthly), default=0)
    if max_val <= 10:
        axis_top = max(max_val, 4)
    elif max_val <= 40:
        axis_top = ((max_val + 9) // 10) * 10
    elif max_val <= 100:
        axis_top = ((max_val + 19) // 20) * 20
    else:
        axis_top = ((max_val + 49) // 50) * 50

    peak = max((m for m in monthly if m["total"] > 0), key=lambda m: m["total"], default=None)

    x0, x1 = 62, 598
    base_y = 258
    max_h = 132
    gap = 9
    n = len(monthly)
    bw = (x1 - x0 - gap * (n - 1)) / n if n else 28

    grid = []
    for frac in (0.0, 0.5, 1.0):
        gy = base_y - frac * max_h
        val = round(axis_top * frac)
        grid.append(
            f'<line x1="{x0 - 8}" y1="{gy:.1f}" x2="{x1 + 4}" y2="{gy:.1f}" '
            f'stroke="{RULE}" stroke-width="1" {"stroke-dasharray=\"3 4\"" if frac > 0 else ""}/>'
            f'<text x="{x0 - 15}" y="{gy + 4:.1f}" text-anchor="end" '
            f'font-family="{MONO}" font-size="10.5" fill="{FAINT}">{val}</text>'
        )

    bars = []
    pts = []
    dots_svg = []
    beacon_svg = ""
    for i, m in enumerate(monthly):
        cnt = m["total"]
        is_partial = i == n - 1
        is_peak = peak is not None and m is peak
        bx = x0 + i * (bw + gap)
        cx = bx + bw / 2
        lbl = dt.date.fromisoformat(m["month"] + "-01").strftime("%b")
        delay = 0.25 + i * 0.055

        if cnt == 0:
            py = base_y - 2
            bars.append(
                f'<rect class="f" style="animation-delay:{delay:.2f}s" '
                f'x="{bx:.1f}" y="{base_y - 3}" width="{bw:.1f}" height="3" rx="1.5" '
                f'fill="#21262d"><title>{lbl}: 0 contributions</title></rect>'
            )
        else:
            bh = max(6, round(cnt / axis_top * max_h))
            py = base_y - bh
            fill = TEAL if is_peak else (AMBER if is_partial else GREEN_MID)
            val_color = TEAL if is_peak else (AMBER if is_partial else INK_BODY)
            bars.append(
                f'<rect class="g" style="animation-delay:{delay:.2f}s" '
                f'x="{bx:.1f}" y="{py}" width="{bw:.1f}" height="{bh}" rx="4" '
                f'fill="{fill}"><title>{lbl}: {cnt} contribution{"s" if cnt != 1 else ""}</title></rect>'
                f'<text class="f" style="animation-delay:{delay + 0.30:.2f}s" '
                f'x="{cx:.1f}" y="{py - 11}" text-anchor="middle" '
                f'font-family="{MONO}" font-size="10.5" fill="{val_color}">{cnt}</text>'
            )
            if is_peak:
                beacon_svg = (
                    f'<circle class="pg" style="animation-delay:1.3s" cx="{cx:.1f}" cy="{py + 3:.1f}" '
                    f'r="6" fill="none" stroke="{TEAL}" stroke-width="1.3"/>'
                )
            if is_partial:
                bars.append(
                    f'<rect class="live" x="{bx + 2:.1f}" y="{py:.1f}" width="{bw - 4:.1f}" '
                    f'height="2.5" rx="1.2" fill="#ffd2ad"/>'
                )

        pts.append((cx, py))
        if cnt > 0:
            dots_svg.append(
                f'<circle class="pp" style="animation-delay:{0.9 + i * 0.06:.2f}s" '
                f'cx="{cx:.1f}" cy="{py:.1f}" r="2.6" fill="{BG}" stroke="{TEAL if is_peak else (AMBER if is_partial else INK)}" stroke-width="1.4"/>'
            )

        bars.append(
            f'<text class="f" style="animation-delay:{delay:.2f}s" '
            f'x="{cx:.1f}" y="{base_y + 20}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="11" fill="{INK_BODY if (is_peak or is_partial) else MUTED}">{lbl}</text>'
        )

    # Smooth polyline trend curve swept left-to-right over the bars
    trend_path = ""
    if pts:
        d_str = "M " + " L ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        trend_path = (
            f'<path class="dl" style="animation-delay:0.85s" d="{d_str}" '
            f'fill="none" stroke="{INK}" stroke-opacity="0.32" stroke-width="1.4" '
            f'stroke-linejoin="round" stroke-linecap="round"/>'
        )

    leg_y = 300
    legend = (
        f'<g class="f" {d(0.9)}>'
        f'<rect x="{x0}" y="{leg_y - 8}" width="8" height="8" rx="2" fill="{GREEN_MID}"/>'
        f'<text x="{x0 + 13}" y="{leg_y}" font-family="{MONO}" font-size="10.5" fill="{MUTED}">active month</text>'
        f'<rect x="{x0 + 114}" y="{leg_y - 8}" width="8" height="8" rx="2" fill="{TEAL}"/>'
        f'<text x="{x0 + 127}" y="{leg_y}" font-family="{MONO}" font-size="10.5" fill="{MUTED}">peak month</text>'
        f'<rect x="{x0 + 218}" y="{leg_y - 8}" width="8" height="8" rx="2" fill="{AMBER}"/>'
        f'<text x="{x0 + 231}" y="{leg_y}" font-family="{MONO}" font-size="10.5" fill="{MUTED}">current month</text>'
        f"</g>"
    )

    sx = 640
    streak_lbl = "current streak · also longest" if (cur_streak >= long_streak and cur_streak > 0) else f"current streak · longest {long_streak}d"
    stats = [
        (cur_streak, " days", streak_lbl, AMBER),
        (long_streak, " days", "longest streak this year", TEAL),
        (active_days, f" / {total_days}", f"active · best {best_day['count']} ({best_date_lbl})", GREEN),
    ]
    side = [f'<line x1="620" y1="36" x2="620" y2="{h - 32}" stroke="{RULE}" stroke-width="1"/>']
    for i, (num, suf, desc, acc) in enumerate(stats):
        sy = 86 + i * 82
        num_svg = count_up(
            num,
            sx + 14,
            sy,
            f'font-family="{SANS}" font-weight="600" font-size="30" letter-spacing="-0.8" fill="{INK}"',
            begin=0.5 + i * 0.14,
            dur=0.85,
            frames=12,
            suffix_svg=f'<tspan font-family="{MONO}" font-weight="400" font-size="13.5" fill="{MUTED}">{escape(suf)}</tspan>',
        )
        side.append(
            f'<g class="r" {d(0.45 + i * 0.14)}>'
            f'<rect x="{sx}" y="{sy - 26}" width="3" height="28" rx="1.5" fill="{acc}" opacity="0.9"/>'
            f'{num_svg}'
            f'<text x="{sx + 14}" y="{sy + 21}" font-family="{MONO}" font-size="10.8" fill="{MUTED}">{escape(desc)}</text>'
            f"</g>"
        )
        if i < 2:
            side.append(f'<line class="f" {d(0.55)} x1="{sx}" y1="{sy + 39}" x2="848" y2="{sy + 39}" stroke="{RULE}" stroke-width="1"/>')

    range_lbl = ""
    if days:
        s_lbl = dt.date.fromisoformat(days[0]["date"]).strftime("%b %Y")
        e_lbl = dt.date.fromisoformat(days[-1]["date"]).strftime("%b %Y")
        range_lbl = f"{s_lbl} - {e_lbl}"

    headline_svg = count_up(
        total,
        38,
        88,
        f'font-family="{SANS}" font-weight="600" font-size="38" letter-spacing="-1.2" fill="{INK}"',
        begin=0.18,
        dur=1.1,
        frames=18,
        suffix_svg=f' <tspan font-weight="400" font-size="22" fill="{MUTED}">contributions in the last year</tspan>',
    )

    body = f"""
<defs>
  <clipPath id="act-clip"><rect width="{W}" height="{h}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#act-clip)">
  <rect width="{W}" height="{h}" fill="{BG}"/>
  <rect width="{W}" height="3" fill="{GREEN}" opacity="0.85"/>
  <rect class="bm" style="animation-delay:0.8s" x="0" y="0" width="160" height="3" fill="{TEAL}"/>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="14" fill="none" stroke="{BORDER}" stroke-width="1"/>

<g class="f" {d(0.1)}>
  <text x="38" y="46" font-family="{MONO}" font-size="11.5" letter-spacing="1" fill="{MUTED}">MONTHLY CONTRIBUTIONS  ·  {escape(range_lbl.upper())}</text>
  {headline_svg}
</g>

{''.join(grid)}
{''.join(bars)}
{trend_path}
{beacon_svg}
{''.join(dots_svg)}
{legend}
{''.join(side)}
"""
    write(
        "activity.svg",
        svg_wrap(
            W,
            h,
            body,
            ["sans", "sans-b", "mono"],
            f"Monthly GitHub activity: {total} contributions across {len(monthly)} months, current streak {cur_streak} days, longest streak {long_streak} days.",
        ),
    )


# ---- 4 · Project Micro-Widgets (unique animation per repo!) ------------------
def project_widget(slug):
    """Tiny 76x22 animated domain signature placed safely in the header slot (x=156..232, y=22..44)."""
    if slug == "smartgram-pro":
        # GIS Asset Radar: 3 linked village pins with staggered sonar pings
        return f"""
<g transform="translate(158 22)">
  <polygon points="10,16 36,4 64,14 42,20" fill="{TEAL}" fill-opacity="0.08" stroke="{TEAL}" stroke-opacity="0.45" stroke-width="0.9" stroke-dasharray="2 2"/>
  <circle class="pg" style="animation-delay:0.0s" cx="10" cy="16" r="3.2" fill="none" stroke="{TEAL}" stroke-width="1"/>
  <circle class="pg" style="animation-delay:0.75s" cx="36" cy="4" r="3.2" fill="none" stroke="{TEAL}" stroke-width="1"/>
  <circle class="pg" style="animation-delay:1.5s" cx="64" cy="14" r="3.2" fill="none" stroke="{TEAL}" stroke-width="1"/>
  <circle cx="10" cy="16" r="2.1" fill="{TEAL}"/>
  <circle cx="36" cy="4" r="2.1" fill="{TEAL}"/>
  <circle cx="64" cy="14" r="2.1" fill="{TEAL}"/>
</g>"""
    if slug == "chaos-engineering-simulator":
        # Circuit Breaker Mini-Sim: auth -> payment -> inventory fault/trip/recover cycle
        return f"""
<g transform="translate(158 22)">
  <line x1="12" y1="11" x2="34" y2="11" stroke="{TEAL}" stroke-width="1.2" stroke-opacity="0.7"/>
  <line class="fltl" x1="38" y1="11" x2="62" y2="11" stroke="{TEAL}" stroke-width="1.2" stroke-dasharray="3 2"/>
  <circle cx="10" cy="11" r="4" fill="{BG_ELEV}" stroke="{GREEN}" stroke-width="1.4"/>
  <circle cx="36" cy="11" r="4" fill="{BG_ELEV}" stroke="{AMBER}" stroke-width="1.4"/>
  <circle class="flt" cx="64" cy="11" r="4" fill="{GREEN}"/>
  <circle class="pg" style="animation-delay:2.1s" cx="64" cy="11" r="4" fill="none" stroke="{RED}" stroke-width="1"/>
</g>"""
    if slug == "veriwrite":
        # Document Scan Beam sweeping across minimal sentence lines
        return f"""
<g transform="translate(162 23)">
  <rect x="0" y="1" width="58" height="2.6" rx="1.3" fill="#2c3e50"/>
  <rect x="0" y="6.8" width="46" height="2.6" rx="1.3" fill="{BLUE}" fill-opacity="0.75"/>
  <rect x="0" y="12.6" width="54" height="2.6" rx="1.3" fill="#2c3e50"/>
  <rect x="0" y="18.4" width="38" height="2.6" rx="1.3" fill="{BLUE}" fill-opacity="0.5"/>
  <rect class="scl" x="0" y="-1" width="2.2" height="23" rx="1.1" fill="{BLUE}"/>
</g>"""
    return ""


def repo_card(idx, name, tag, desc_lines, stack, lang, lang_color, accent, right_meta,
              title_size=20, delay=0.2):
    h = 248
    left = 4 * idx
    right = 8 - 4 * idx
    slug = name.lower()
    desc_svg = "".join(
        f'<text x="22" y="{98 + i * 19}" font-family="{SANS}" font-size="13.5" fill="{INK_BODY}">{escape(line)}</text>'
        for i, line in enumerate(desc_lines)
    )
    body = f"""
<defs>
  <clipPath id="rc-{idx}"><rect width="{TILE_W:.3f}" height="{h}" rx="14"/></clipPath>
  <linearGradient id="gl-{idx}" x1="0" x2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".5" stop-color="#fff" stop-opacity=".07"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
</defs>
<g clip-path="url(#rc-{idx})">
  <rect width="{TILE_W:.3f}" height="{h}" fill="{BG}"/>
  <rect width="{TILE_W:.3f}" height="3" fill="{accent}" opacity="0.88"/>
  <rect class="bm" style="animation-delay:{idx * 1.4:.2f}s" x="0" y="0" width="90" height="3" fill="#ffffff" opacity="0.55"/>
  <rect class="sh" style="animation-delay:{delay + 1.2:.2f}s" x="0" y="-20" width="84" height="{h + 40}" fill="url(#gl-{idx})" transform="translate(-280 0)"/>
</g>
<rect x="0.5" y="0.5" width="{TILE_W - 1:.3f}" height="{h - 1}" rx="14" fill="none" stroke="{BORDER}" stroke-width="1"/>

<g class="r" {d(delay)}>
  <rect class="live" style="animation-delay:{idx * 0.4:.2f}s" x="22" y="29" width="7" height="7" rx="2" fill="{accent}"/>
  <text x="36" y="36.5" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{MUTED}">{escape(tag)}</text>
  {project_widget(slug)}
  <text class="nu" x="{TILE_W - 22:.1f}" y="38" text-anchor="end" font-family="{MONO}" font-size="14" fill="{accent}">&#8599;</text>

  <text x="22" y="69" font-family="{SANS}" font-weight="600" font-size="{title_size}" letter-spacing="-0.4" fill="{INK}">{escape(name)}</text>
  {desc_svg}
</g>

{mono_chip_row(stack, 22, 154, TILE_W - 44, font_size=10.5, pad_x=7, h=20, gap_x=5, gap_y=5, delay=delay + 0.16)}

<g class="f" {d(delay + 0.28)}>
  <line x1="22" y1="{h - 40}" x2="{TILE_W - 22:.1f}" y2="{h - 40}" stroke="{RULE}" stroke-width="1"/>
  <circle cx="27" cy="{h - 20}" r="4.5" fill="{lang_color}"/>
  <text x="38" y="{h - 16}" font-family="{MONO}" font-size="11.5" fill="{INK_BODY}">{escape(lang)}</text>
  <text x="{TILE_W - 22:.1f}" y="{h - 16}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}">{escape(right_meta)}</text>
</g>
"""
    write(
        f"repo-{slug}.svg",
        svg_wrap(
            TILE_W,
            h,
            body,
            ["sans", "sans-b", "mono"],
            f"{name}: {' '.join(desc_lines)} Built with {', '.join(stack)}.",
            left=left,
            right=right,
        ),
    )


# ---- 5 · Coming Soon Card (SakshyaVerify: marching-ants blueprint) -----------
def coming_soon_card():
    h = 88
    body = f"""
<defs>
  <clipPath id="sk-clip"><rect width="{W}" height="{h}" rx="14"/></clipPath>
  <linearGradient id="sk-scan" x1="0" x2="1">
    <stop offset="0" stop-color="{SLATE}" stop-opacity="0"/>
    <stop offset=".5" stop-color="{SLATE}" stop-opacity="0.06"/>
    <stop offset="1" stop-color="{SLATE}" stop-opacity="0"/>
  </linearGradient>
</defs>
<g clip-path="url(#sk-clip)">
  <rect width="{W}" height="{h}" fill="{BG}"/>
  <rect class="scan" x="0" y="0" width="160" height="{h}" fill="url(#sk-scan)"/>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="14" fill="none" stroke="{BORDER}" stroke-width="1"/>
<rect class="ants" x="8" y="8" width="{W - 16}" height="{h - 16}" rx="9" fill="none" stroke="{BORDER_DASH}" stroke-width="1.1" stroke-dasharray="6 5"/>
<g class="r" {d(0.2)}>
  <rect class="live" x="28" y="40" width="8" height="8" rx="2" fill="{SLATE}"/>
  <text x="48" y="40" font-family="{SANS}" font-weight="600" font-size="18.5" letter-spacing="-0.3" fill="{INK}">SakshyaVerify</text>
  <text x="48" y="60" font-family="{MONO}" font-size="12" fill="{MUTED}">Not public yet  ·  Repository details will be linked once released</text>
  <rect x="{W - 166}" y="29" width="138" height="30" rx="15" fill="{BG_SUBTLE}" stroke="{BORDER_DASH}" stroke-width="1"/>
  <text x="{W - 110}" y="48" text-anchor="middle" font-family="{MONO}" font-size="11.2" letter-spacing="0.8" fill="{SLATE}">COMING SOON</text>
  <circle class="dw" style="animation-delay:0.0s" cx="{W - 56}" cy="44" r="1.8" fill="{SLATE}"/>
  <circle class="dw" style="animation-delay:0.25s" cx="{W - 49}" cy="44" r="1.8" fill="{SLATE}"/>
  <circle class="dw" style="animation-delay:0.5s" cx="{W - 42}" cy="44" r="1.8" fill="{SLATE}"/>
</g>
"""
    write(
        "repo-sakshyaverify.svg",
        svg_wrap(W, h, body, ["sans-b", "mono"], "SakshyaVerify: coming soon, repository not public yet."),
    )


PROJECTS = [
    dict(
        idx=0,
        name="SmartGram-Pro",
        tag="PROJECT 01",
        desc_lines=[
            "Multi-tenant village governance",
            "for complaints, notices, schemes,",
            "and interactive GIS asset maps.",
        ],
        stack=["Flask", "React", "ECS Fargate", "DynamoDB", "CloudFormation"],
        lang="Python",
        lang_color=PY_BLUE,
        accent=TEAL,
        right_meta="AWS · CI/CD",
        title_size=20,
    ),
    dict(
        idx=1,
        name="Chaos-Engineering-Simulator",
        tag="PROJECT 02",
        desc_lines=[
            "Injects service failures to test",
            "retries, circuit breakers, and",
            "fallbacks with zero dependencies.",
        ],
        stack=["Python stdlib", "CLI", "Docker", "HTML/CSS"],
        lang="Python",
        lang_color=PY_BLUE,
        accent=AMBER,
        right_meta="Resilience",
        title_size=15.5,
    ),
    dict(
        idx=2,
        name="VeriWrite",
        tag="PROJECT 03",
        desc_lines=[
            "Rule-based AI writing detector",
            "with sentence-level scoring and",
            "browser-first writing tools.",
        ],
        stack=["TypeScript", "React", "Vite", "Tailwind CSS", "TipTap"],
        lang="TypeScript",
        lang_color=TS_BLUE,
        accent=BLUE,
        right_meta="Client + API",
        title_size=20,
    ),
]


def render_preview():
    hero()
    p = PROJECTS[0]
    repo_card(**p, delay=0.2)


def render_all():
    with open(DATA, "r", encoding="utf-8") as fp:
        data = json.load(fp)
    hero()
    activity(data)
    for i, p in enumerate(PROJECTS):
        repo_card(**p, delay=0.2 + i * 0.1)
    coming_soon_card()
    for slug, heading, cmd, accent in [
        ("activity", "Contributions", "$ ./contributions.sh", GREEN),
        ("whoami", "About", "$ whoami", AMBER),
        ("projects", "Projects", "$ ls projects/", TEAL),
    ]:
        section_title(slug, heading, cmd, accent, "dark")
        section_title(slug, heading, cmd, accent, "light")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true", help="Generate hero + one project card only")
    args = parser.parse_args()
    if args.preview:
        render_preview()
    else:
        render_all()

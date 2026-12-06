"""Section titles, about, this year, workshop, links, footer."""
import datetime as dt
import math

from kit import Svg, card, grad, arrow, r1, wrap, path_d, smooth_d
import hero

W = 1000
EASE = "cubic-bezier(.45,0,.55,1)"


def lbl(svg, x, y, s, T, anchor="start", size=11, color=None):
    return svg.text(x, y, s, "sans", size, color or T["ink3"], anchor)


# ------------------------------------------------------------------ section title
def header(T, a, b, note):
    svg = Svg(W, 104, T, f"{a} {b}")
    grad(svg, "hg", T, 0, 0, W, 0, user=True)
    svg.add(svg.spans(0, 66, [(a + " ", "serif", T["ink"]), (b, "serifi", T["ink"])], 58, ls=-0.6))
    svg.add(svg.text(W, 62, note, "serifi", 18, T["ink3"], "end"))
    svg.defs.append('<linearGradient id="fd" x1="0" x2="1"><stop offset="0" stop-color="#fff"/>'
                    '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                    f'<mask id="fm"><rect width="{W}" height="104" fill="url(#fd)"/></mask>')
    svg.add(f'<g mask="url(#fm)"><line x1="0" y1="92" x2="{W}" y2="92" stroke="{T["hair2"]}"/>')
    svg.css.append(f"@keyframes gl{{0%{{transform:translateX(-180px)}}100%{{transform:translateX({W}px)}}}}"
                   f".gl{{animation:gl 9s {EASE} infinite}}")
    svg.add(f'<rect x="0" y="91" width="180" height="2" fill="url(#hg)" class="gl"/></g>')
    return svg.render()


# ------------------------------------------------------------------ about, with a rotating Lorenz attractor
def lorenz_states(nstates=8, npts=700):
    s, r, b = 10.0, 28.0, 8 / 3
    x, y, z = 0.1, 0.0, 0.0
    dt_ = 0.005
    P = []
    for i in range(1500 + npts * 6):
        dx, dy, dz = s * (y - x), x * (r - z) - y, x * y - b * z
        x, y, z = x + dx * dt_, y + dy * dt_, z + dz * dt_
        if i >= 1500 and i % 6 == 0:
            P.append((x, y, z - 25))
    states = []
    for k in range(nstates):
        th = 2 * math.pi * k / nstates
        c, sn = math.cos(th), math.sin(th)
        states.append([(px * c - py * sn, pz) for px, py, pz in P])
    return states


def about(T, S):
    H = 560
    svg = Svg(W, H, T, "About Shreyas Fegade.")
    grad(svg, "ag", T, 60, 0, 440, 0, user=True)
    svg.defs.append(f'<radialGradient id="ab" cx="0.25" cy="0.5" r="0.5"><stop offset="0" stop-color="{T["p2"]}" stop-opacity="{T["glow"]*0.9:.3f}"/>'
                    f'<stop offset="1" stop-color="{T["p3"]}" stop-opacity="0"/></radialGradient>'
                    f'<clipPath id="ac"><rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="28"/></clipPath>')
    svg.add(card(svg, r=28))
    svg.add('<g clip-path="url(#ac)">', f'<rect width="{W}" height="{H}" fill="url(#ab)"/>', "</g>")
    states = lorenz_states()
    cx, cy, sc = 250, 270, 8.6
    ds = [path_d([(cx + u * sc, cy - v * sc) for u, v in st]) for st in states]
    vals = ";".join(ds + [ds[0]])
    n = len(ds)
    kt = ";".join(f"{i/n:.4f}" for i in range(n)) + ";1"
    ks = ";".join([".45 0 .55 1"] * n)
    svg.css.append("@keyframes dw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
                   ".lz{stroke-dasharray:1;animation:dw 6s cubic-bezier(.6,0,.3,1) both}")
    svg.add(f'<path d="{ds[0]}" stroke="url(#ag)" stroke-width="0.8" stroke-opacity="0.95" stroke-linejoin="round" pathLength="1" class="lz">'
            f'<animate attributeName="d" dur="{n*3}s" repeatCount="indefinite" calcMode="spline" keyTimes="{kt}" keySplines="{ks}" values="{vals}"/></path>')
    svg.add(svg.text(60, H - 44, "Lorenz attractor, slowly turning", "serifi", 15, T["ink3"]))
    x = 520
    svg.add(svg.text(x, 92, "About", "serifi", 17, T["ink3"]))
    lines = ["Computer science student at", "Manipal University Jaipur."]
    for i, ln in enumerate(lines):
        svg.add(svg.text(x - 1, 140 + i * 38, ln, "serif", 34, T["ink"], ls=-0.3))
    rows = [
        ("Degree", "B.Tech in Computer Science, 2025 to 2029"),
        ("Quant", "Hidden Markov models, walk-forward backtests"),
        ("Systems", "Local-first desktop software in Rust; MCP"),
        ("Web", "React, Svelte, Next.js, FastAPI"),
        ("Languages", "TypeScript, Python, Rust, SQL, Java, C"),
        ("Elsewhere", "shreyas.info"),
    ]
    y = 290
    for k, v in rows:
        svg.add(f'<line x1="{x}" y1="{y-20}" x2="{W-52}" y2="{y-20}" stroke="{T["hair"]}"/>')
        svg.add(lbl(svg, x, y, k, T, size=12.5), svg.text(x + 96, y, v, "sans", 13.5, T["ink2"]))
        y += 36
    return svg.render()


# ------------------------------------------------------------------ this year
def year(T, S):
    H = 500
    svg = Svg(W, H, T, f"{S['contrib']:,} contributions in the last year.")
    grad(svg, "yg", T, 60, 0, W - 60, 0, user=True)
    svg.add(card(svg, r=28))
    P = 52
    busiest = dt.date.fromisoformat(S["busiest"]["date"]).strftime("%d %B").lstrip("0")
    figs = [(f"{S['contrib']:,}", "contributions in the last twelve months"),
            (f"{S['active']}", "days with at least one"),
            (f"{S['longest']}", "days, the longest unbroken run"),
            (f"{S['busiest']['contributionCount']}", f"on the busiest day, {busiest}")]
    cw = (W - 2 * P) / 4
    for i, (num, sub) in enumerate(figs):
        x = P + i * cw
        svg.add(svg.text(x - 2, 112, num, "serif", 68, T["ink"], ls=-1))
        for j, ln in enumerate(wrap(sub, "sans", 12.5, cw - 30)):
            svg.add(lbl(svg, x, 140 + j * 18, ln, T, size=12.5))
    weeks = S["weeks"]
    cell, gap = 13.2, 3.4
    gx, gy = P, 222
    mx = max(d["contributionCount"] for d in S["days"]) or 1
    svg.css.append("@keyframes hm{0%{opacity:0;transform:scale(.3)}100%{opacity:1;transform:scale(1)}}")
    last_m = None
    for wi, wk in enumerate(weeks):
        x = gx + wi * (cell + gap)
        days = wk["contributionDays"]
        m = dt.date.fromisoformat(days[0]["date"]).strftime("%b")
        if m != last_m and wi < len(weeks) - 2:
            svg.add(lbl(svg, x, gy - 14, m, T, size=11))
            last_m = m
        g = [f'<g style="animation:hm .9s {EASE} {wi*0.025:.2f}s both;transform-box:fill-box;transform-origin:center">']
        for d in days:
            row = (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7
            c = d["contributionCount"]
            yy = r1(gy + row * (cell + gap))
            if c == 0:
                g.append(f'<rect x="{r1(x)}" y="{yy}" width="{cell}" height="{cell}" rx="4" fill="{T["bg3"]}"/>')
            else:
                o = 0.28 + 0.72 * (c / mx) ** 0.55
                g.append(f'<rect x="{r1(x)}" y="{yy}" width="{cell}" height="{cell}" rx="4" fill="url(#yg)" fill-opacity="{o:.2f}"/>')
        g.append("</g>")
        svg.add(*g)
    hb = gy + 7 * (cell + gap)
    svg.add(lbl(svg, P, hb + 26, f"{S['commits']} commits, {S['prs']} pull requests and {S['issues']} issues; {S['private']} of the year's contributions are in private repositories.", T, size=12))
    ly = hb + 74
    svg.add(svg.text(P, ly, "Written in", "serifi", 17, T["ink3"]))
    langs = S["langs"][:6]
    top = langs[0][1]
    colw = (W - 2 * P - 120) / 3
    for i, (name, v) in enumerate(langs):
        cx = P + 120 + (i % 3) * colw
        yy = ly - 4 + (i // 3) * 34
        svg.add(svg.text(cx, yy, name, "sans", 13.5, T["ink"]))
        svg.add(lbl(svg, cx + colw - 30, yy, f"{v*100:.0f}%", T, "end", 12))
        bw = (colw - 30) * v / top
        svg.add(f'<rect x="{cx:.0f}" y="{yy+9}" width="{colw-30:.0f}" height="2" rx="1" fill="{T["hair"]}"/>',
                f'<rect x="{cx:.0f}" y="{yy+9}" width="{bw:.0f}" height="2" rx="1" fill="url(#yg)"/>')
    svg.add(svg.text(W - P, H - 28, f"Rebuilt every morning by a GitHub Action. Last run {dt.date.fromisoformat(S['fetched']).strftime('%d %B %Y').lstrip('0')}.",
                     "serifi", 14, T["ink3"], "end"))
    return svg.render()


# ------------------------------------------------------------------ workshop
SMALL = [
    ("cortex", "A developer workspace", "Cortex", "Terminal, browser, files, tasks and a multi-provider AI context engine in one keyboard-driven app.", "Electron · React · SQLite"),
    ("chronicle", "Focus tracking", "Chronicle", "Foreground-window activity becomes a Shannon-entropy focus score, in a hand-built D3 dashboard. Fully local.", "Python · D3"),
    ("axle", "Object-oriented Java", "AXLE", "A vehicle rental system with a Java back end and a site built around a Blender-rendered scroll film.", "Java · three.js · GSAP"),
]


def small(T, kicker, title, desc, stack):
    w, h = 330, 250
    svg = Svg(w, h, T, f"{title}. {desc}")
    svg.add(card(svg))
    P = 30
    svg.add(svg.text(P, 46, kicker, "serifi", 16, T["ink3"]))
    svg.add(f'<circle cx="{w-P-15}" cy="40" r="15" stroke="{T["hair2"]}"/>', arrow(w - P - 19.5, 35.5, 9, T["ink2"]))
    svg.add(svg.text(P - 1, 90, title, "serif", 34, T["ink"], ls=-0.3))
    y = 122
    for ln in wrap(desc, "sansl", 14, w - 2 * P)[:4]:
        svg.add(svg.text(P, y, ln, "sansl", 14, T["ink2"]))
        y += 21
    svg.add(lbl(svg, P, h - 26, stack, T, size=12.5))
    return svg.render()


# ------------------------------------------------------------------ links
BUTTONS = [("site", "shreyas.info", "Website"), ("linkedin", "LinkedIn", "Profile"),
           ("mail", "Email", "Write to me"), ("github", "Repositories", "All of them")]


def button(T, label, kicker):
    w, h = 240, 76
    svg = Svg(w, h, T, label)
    svg.add(f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="38" fill="{T["bg"]}" stroke="{T["hair"]}"/>')
    svg.add(lbl(svg, 30, 32, kicker, T, size=11.5))
    svg.add(svg.text(29, 56, label, "serif", 22, T["ink"]))
    svg.add(arrow(w - 44, 31, 11, T["ink2"]))
    return svg.render()


# ------------------------------------------------------------------ footer
def footer(T, S):
    H = 420
    svg = Svg(W, H, T, "Get in touch: shreyas.info, shreyasf@icloud.com.")
    grad(svg, "rg", T, 0, 0, W, 0, user=True)
    svg.defs.append(f'<clipPath id="fc"><rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="28"/></clipPath>'
                    f'<linearGradient id="fm" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                    f'<stop offset="0.15" stop-color="#fff"/><stop offset="0.85" stop-color="#fff"/>'
                    f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                    f'<mask id="mk"><rect width="{W}" height="{H}" fill="url(#fm)"/></mask>')
    svg.add(card(svg, r=28))
    svg.add('<g clip-path="url(#fc)" mask="url(#mk)">',
            *hero.ribbon(svg, T, 300, 90, 36, 24, 17, turb=30, amp=16, twist=0.9, dur=22, draw=False, turb_end=0.4),
            "</g>")
    P = 56
    svg.add(svg.text(P, 76, "Contact", "serifi", 17, T["ink3"]))
    svg.add(svg.spans(P - 1, 138, [("Get in ", "serif", T["ink"]), ("touch.", "serifi", T["ink"])], 52, ls=-0.5))
    svg.add(svg.text(P, 180, "shreyas.info    ·    shreyasf@icloud.com", "sans", 16, T["ink2"]))
    svg.add(lbl(svg, P, H - 34, "Shreyas Fegade, 2026", T, size=12.5))
    svg.add(lbl(svg, W - P, H - 34, "Set in Instrument Serif and Manrope. Drawn in Python.", T, "end", 12.5))
    return svg.render()


def jobs(S):
    J = [
        ("h-work", lambda T: header(T, "Selected", "work", "six projects, all live")),
        ("h-about", lambda T: header(T, "About", "me", "")),
        ("h-year", lambda T: header(T, "This", "year", "on GitHub")),
        ("h-workshop", lambda T: header(T, "Also in", "the workshop", "smaller things")),
        ("about", lambda T: about(T, S)),
        ("year", lambda T: year(T, S)),
        ("footer", lambda T: footer(T, S)),
    ]
    for key, kicker, title, desc, stack in SMALL:
        J.append((f"ws-{key}", (lambda a, b, c, d: lambda T: small(T, a, b, c, d))(kicker, title, desc, stack)))
    for key, label, kicker in BUTTONS:
        J.append((f"btn-{key}", (lambda l, k: lambda T: button(T, l, k))(label, kicker)))
    return J

"""Project cards: an inset 'plate' showing what the project does, then quiet editorial type."""
import math
import random

from kit import Svg, card, grad, arrow, measure, r1, wrap, path_d, plen, smooth_d

CW, CH = 500, 470
VH = 236   # plate bottom
M = 10     # plate inset
PAD = 30
EASE = "cubic-bezier(.45,0,.55,1)"

PROJECTS = [
    dict(key="tacit", kicker="A context layer for your laptop", title="Tacit", status="Site",
         desc="Understands what's on screen and hands it to every AI you use, locally, with personal data masked and every read logged.",
         stack=["Rust", "Tauri 2", "Svelte 5", "MCP"]),
    dict(key="regime", kicker="Hidden market regimes", title="REGIME", status="Live",
         desc="A four-state Gaussian HMM reads every NIFTY 50 stock's history as bullish, accumulation, bearish or crisis, then backtests the labels after real costs.",
         stack=["Python", "hmmlearn", "Canvas"]),
    dict(key="unbored", kicker="Recommendation engine", title="Unbored", status="Live",
         desc="A hybrid semantic and BM25 engine runs entirely in your browser; a language model makes the final call and explains it in a sentence.",
         stack=["React 19", "TypeScript", "Web Workers"]),
    dict(key="forensics", kicker="A privacy X-ray for files", title="Forensics", status="Live",
         desc="Finds GPS, authors, edit history and hidden payloads in photos, videos, PDFs and Office files, then strips them without re-encoding a pixel.",
         stack=["TypeScript", "Binary parsing", "No dependencies"]),
    dict(key="pitwall", kicker="Relational database", title="Pit Wall", status="Live",
         desc="The 2023 season as a 21-table MySQL database, with views, procedures, triggers and role-based security, explored through a live demo.",
         stack=["MySQL 8.4", "FastAPI", "React"]),
    dict(key="kmap", kicker="PDF to knowledge graph", title="Knowledge Mapper", status="Live",
         desc="Turns a dense PDF into an interactive map of how its ideas connect: a three-stage LLM pipeline feeding a graph renderer written from scratch.",
         stack=["Next.js", "FastAPI", "Canvas"]),
]


def frame(T, p, viz):
    svg = Svg(CW, CH, T, f"{p['title']}. {p['kicker']}. {p['desc']}")
    grad(svg, "pg", T, 0, 0, CW, 0, user=True)
    svg.defs.append(
        f'<clipPath id="vc"><rect x="{M}" y="{M}" width="{CW-2*M}" height="{VH-M}" rx="16"/></clipPath>'
        f'<radialGradient id="pl" cx="0.85" cy="0.1" r="0.9"><stop offset="0" stop-color="{T["p2"]}" stop-opacity="{T["glow"]*0.8:.3f}"/>'
        f'<stop offset="1" stop-color="{T["p3"]}" stop-opacity="0"/></radialGradient>')
    svg.add(card(svg))
    svg.add('<g clip-path="url(#vc)">', f'<rect width="{CW}" height="{VH}" fill="{T["bg2"]}"/>',
            f'<rect width="{CW}" height="{VH}" fill="url(#pl)"/>')
    viz(svg, T)
    svg.add("</g>")
    # kicker + open affordance
    y = VH + 44
    svg.add(svg.text(PAD, y, p["kicker"], "serifi", 17, T["ink3"]))
    svg.add(f'<circle cx="{CW-PAD-15}" cy="{y-6}" r="15" stroke="{T["hair2"]}"/>', arrow(CW - PAD - 19.5, y - 10.5, 9, T["ink2"]))
    svg.add(svg.text(PAD - 2, y + 50, p["title"], "serif", 46, T["ink"], ls=-0.5))
    yy = y + 84
    for ln in wrap(p["desc"], "sansl", 14.5, CW - 2 * PAD)[:3]:
        svg.add(svg.text(PAD, yy, ln, "sansl", 14.5, T["ink2"]))
        yy += 22.5
    # footer: stack and status
    svg.add(f'<line x1="{PAD}" y1="{CH-58}" x2="{CW-PAD}" y2="{CH-58}" stroke="{T["hair"]}"/>')
    svg.add(svg.text(PAD, CH - 30, "  ·  ".join(p["stack"]), "sans", 12.5, T["ink3"]))
    svg.css.append(f"@keyframes br{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}.br{{animation:br 3s {EASE} infinite}}")
    sw = measure(p["status"], "serifi", 16)
    svg.add(f'<circle cx="{r1(CW-PAD-sw-12)}" cy="{CH-35}" r="3.5" fill="url(#pg)" class="br"/>',
            svg.text(CW - PAD, CH - 30, p["status"], "serifi", 16, T["ink2"], "end"))
    return svg.render()


def label(svg, x, y, s, T, anchor="start", size=11, color=None):
    return svg.text(x, y, s, "sans", size, color or T["ink3"], anchor)


# ------------------------------------------------------------------ plates
def v_tacit(svg, T):
    wins = [(34, 36, 250, 170, "Pull request #412"), (300, 36, 166, 92, "Inbox"), (300, 140, 166, 66, "Terminal")]
    for x, y, w, h, title in wins:
        svg.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{T["bg"]}" stroke="{T["hair"]}"/>',
                label(svg, x + 14, y + 22, title, T, size=10.5))
    rnd = random.Random(3)
    yy = 72
    for _ in range(5):
        svg.add(f'<rect x="48" y="{yy}" width="{rnd.randint(110, 210)}" height="5" rx="2.5" fill="{T["hair2"]}"/>')
        yy += 14
    svg.add(label(svg, 48, 160, "Card", T, size=11, color=T["ink2"]))
    svg.add(f'<rect x="80" y="149" width="70" height="16" rx="8" fill="url(#pg)"/>',
            svg.text(115, 161, "•••• 4242", "sansm", 9.5, T["bg"], "middle"))
    svg.add(label(svg, 160, 160, "masked", T, size=11))
    svg.add(label(svg, 48, 184, "Email   a••••@mail.com", T, size=10.5))
    for k in range(3):
        svg.add(f'<rect x="314" y="{70+k*14}" width="{[110, 86, 126][k]}" height="5" rx="2.5" fill="{T["hair2"]}"/>')
    svg.add(svg.text(314, 182, "cargo test", "mono", 9.5, T["ink3"]), svg.text(314, 196, "212 passed", "mono", 9.5, T["ink3"]))
    C = 12
    svg.css.append(
        f"@keyframes f0{{0%,28%{{opacity:1}}36%,92%{{opacity:0}}100%{{opacity:1}}}}"
        f"@keyframes f1{{0%,28%{{opacity:0}}36%,61%{{opacity:1}}69%,100%{{opacity:0}}}}"
        f"@keyframes f2{{0%,61%{{opacity:0}}69%,92%{{opacity:1}}100%{{opacity:0}}}}"
        + "".join(f".f{i}{{animation:f{i} {C}s {EASE} infinite both}}" for i in range(3)))
    for i, (x, y, w, h, _) in enumerate(wins):
        svg.add(f'<g class="f{i}"><rect x="{x-4}" y="{y-4}" width="{w+8}" height="{h+8}" rx="15" stroke="url(#pg)" stroke-width="1.5"/>'
                f'<rect x="{x+w-92}" y="{y+h-11}" width="88" height="20" rx="10" fill="{T["ink"]}"/>'
                + svg.text(x + w - 48, y + h + 3, "read, and logged", "sans", 9.5, T["bg"], "middle") + "</g>")


def v_regime(svg, T):
    rnd = random.Random(21)
    segs = [("acc", 26), ("bull", 34), ("bear", 16), ("crisis", 12), ("acc", 22), ("bull", 40)]
    par = {"bull": (0.55, 1.2), "acc": (0.0, 0.8), "bear": (-0.6, 1.4), "crisis": (-1.6, 3.6)}
    col = {"bull": (T["p3"], 0.13), "acc": (T["ink3"], 0.05), "bear": (T["p1"], 0.14), "crisis": (T["p2"], 0.24)}
    n = sum(s for _, s in segs)
    x0, x1, yt, yb = 34, CW - 34, 58, 206
    vals = [0.0]
    for r, s in segs:
        mu, sd = par[r]
        for _ in range(s):
            vals.append(vals[-1] + mu + rnd.gauss(0, sd))
    lo, hi = min(vals), max(vals)
    X = lambda i: x0 + i / n * (x1 - x0)
    Y = lambda v: yb - (v - lo) / (hi - lo) * (yb - yt)
    C = 12
    svg.css.append(f"@keyframes bd{{0%,30%{{opacity:0}}42%,88%{{opacity:1}}98%,100%{{opacity:0}}}}.bd{{animation:bd {C}s {EASE} infinite both}}")
    i = 0
    bands = []
    for r, s in segs:
        c, o = col[r]
        bands.append(f'<rect x="{r1(X(i))}" y="{yt-12}" width="{r1(X(i+s)-X(i))}" height="{yb-yt+24}" rx="6" fill="{c}" fill-opacity="{o}"/>')
        i += s
    svg.add('<g class="bd">', *bands, "</g>")
    pts = [(X(i), Y(v)) for i, v in enumerate(vals)]
    d = smooth_d(pts[::2] + [pts[-1]])
    svg.css.append(
        f"@keyframes ln{{0%{{stroke-dashoffset:1}}34%,90%{{stroke-dashoffset:0;opacity:1}}98%,100%{{stroke-dashoffset:0;opacity:0}}}}"
        f".ln{{stroke-dasharray:1;animation:ln {C}s {EASE} infinite both}}")
    svg.add(f'<path d="{d}" stroke="{T["ink"]}" stroke-width="1.5" stroke-linejoin="round" pathLength="1" class="ln"/>')
    lx = 34
    for name, key in [("Bullish", "bull"), ("Accumulation", "acc"), ("Bearish", "bear"), ("Crisis", "crisis")]:
        c, o = col[key]
        svg.add(f'<circle cx="{lx+4}" cy="28" r="4" fill="{c}" fill-opacity="{min(1, o*3)}"/>', label(svg, lx + 13, 32, name, T, size=10.5))
        lx += measure(name, "sans", 10.5) + 30
    svg.add(label(svg, CW - 34, 32, "NIFTY 50", T, "end", 10.5))


def v_unbored(svg, T):
    rnd = random.Random(5)
    centers = [(90, 90), (175, 165), (250, 80), (335, 150), (420, 85), (440, 185), (110, 185)]
    pts = []
    for ci, (cx, cy) in enumerate(centers):
        for _ in range(22):
            pts.append((cx + rnd.gauss(0, 20), cy + rnd.gauss(0, 14), ci))
    pts = [(x, y, c) for x, y, c in pts if 22 < x < CW - 22 and 48 < y < VH - 10]
    for x, y, _ in pts:
        svg.add(f'<circle cx="{r1(x)}" cy="{r1(y)}" r="1.8" fill="{T["ink3"]}" opacity="0.55"/>')
    favs = [p for p in pts if p[2] == 3][:3] + [p for p in pts if p[2] == 2][:2]
    cx = sum(p[0] for p in favs) / len(favs)
    cy = sum(p[1] for p in favs) / len(favs)
    near = sorted(pts, key=lambda p: (p[0] - cx) ** 2 + (p[1] - cy) ** 2)
    near = [p for p in near if p not in favs][:7]
    pick = near[2]
    C = 12
    svg.css.append(
        f"@keyframes fa{{0%,4%{{opacity:0;transform:scale(.4)}}14%,90%{{opacity:1;transform:scale(1)}}98%,100%{{opacity:0}}}}"
        f"@keyframes ce{{0%,18%{{opacity:0}}28%,90%{{opacity:1}}98%,100%{{opacity:0}}}}"
        f"@keyframes kn{{0%,26%{{stroke-dashoffset:1}}44%,90%{{stroke-dashoffset:0;opacity:1}}98%,100%{{opacity:0}}}}"
        f"@keyframes pk{{0%,46%{{opacity:0;transform:scale(2)}}56%,90%{{opacity:1;transform:scale(1)}}98%,100%{{opacity:0}}}}"
        f"@keyframes rg{{0%,56%{{opacity:0;transform:scale(1)}}62%{{opacity:.7}}86%,100%{{opacity:0;transform:scale(3.4)}}}}"
        f".fa{{transform-box:fill-box;transform-origin:center;animation:fa {C}s {EASE} infinite both}}"
        f".ce{{animation:ce {C}s {EASE} infinite both}}"
        f".kn{{stroke-dasharray:1;animation:kn {C}s {EASE} infinite both}}"
        f".pk{{transform-box:fill-box;transform-origin:center;animation:pk {C}s cubic-bezier(.2,.8,.2,1) infinite both}}"
        f".rg{{transform-box:fill-box;transform-origin:center;animation:rg {C}s ease-out infinite both}}")
    for x, y, _ in near:
        svg.add(f'<line x1="{r1(cx)}" y1="{r1(cy)}" x2="{r1(x)}" y2="{r1(y)}" stroke="url(#pg)" stroke-width="1" pathLength="1" class="kn"/>')
    for x, y, _ in favs:
        svg.add(f'<circle cx="{r1(x)}" cy="{r1(y)}" r="5" stroke="{T["p1"]}" stroke-width="1.4" fill="{T["bg2"]}" class="fa"/>')
    svg.add(f'<g class="ce"><circle cx="{r1(cx)}" cy="{r1(cy)}" r="3.5" fill="{T["ink"]}"/>'
            + label(svg, cx - 10, cy - 12, "your taste", T, "end", 10.5, T["ink2"]) + "</g>")
    px, py, _ = pick
    svg.add(f'<circle cx="{r1(px)}" cy="{r1(py)}" r="7" stroke="{T["p2"]}" class="rg"/>')
    svg.add(f'<g class="pk"><circle cx="{r1(px)}" cy="{r1(py)}" r="6.5" fill="url(#pg)"/></g>')
    svg.add('<g class="ce">' + svg.text(px + 13, py + 22, "tonight's pick", "serifi", 15, T["ink"]) + "</g>")
    svg.add(label(svg, 34, 32, "2,420 films, shows and anime", T, size=10.5))
    svg.add(f'<circle cx="{CW-104}" cy="28" r="4" stroke="{T["p1"]}" stroke-width="1.3"/>', label(svg, CW - 94, 32, "favourites", T, size=10.5))


def v_forensics(svg, T):
    rows = [
        ("0000", "FF D8 FF E1 1A 2C 45 78", "....,Ex"),
        ("0008", "69 66 00 00 4D 4D 00 2A", "if..MM.*"),
        ("0010", "00 00 00 08 00 0B 01 0F", "........"),
        ("0018", "00 02 00 00 00 06 00 00", "........"),
        ("0020", "88 25 00 04 00 00 00 01", ".%......"),
        ("0028", "00 00 03 2E 01 3B 00 02", ".....;.."),
        ("0030", "00 00 00 0C 00 00 01 14", "........"),
        ("0038", "43 61 6E 6F 6E 00 4C 52", "Canon.LR"),
    ]
    y0, lh = 66, 19
    svg.add(label(svg, 34, 32, "IMG_2047.jpg", T, size=10.5, color=T["ink2"]), label(svg, 112, 32, "4.2 MB", T, size=10.5))
    hits = {4, 5, 7}
    C = 11
    svg.css.append(
        f"@keyframes sb{{0%{{transform:translateY(0)}}100%{{transform:translateY({len(rows)*lh}px)}}}}"
        f".sb{{animation:sb {C*0.6:.1f}s steps({len(rows)},end) infinite}}")
    svg.add(f'<rect x="28" y="{y0-13}" width="266" height="{lh}" rx="6" fill="{T["p2"]}" fill-opacity="0.10" class="sb"/>')
    for i, (off, hx, asc) in enumerate(rows):
        y = y0 + i * lh
        hit = i in hits
        svg.add(svg.text(34, y, off, "mono", 10, T["ink3"]))
        svg.add(svg.text(72, y, hx, "mono", 10, T["p2"] if hit else T["ink2"]))
        svg.add(svg.text(232, y, asc, "mono", 10, T["ink3"]))
    fx, fy = 310, 46
    svg.add(f'<rect x="{fx}" y="{fy}" width="156" height="158" rx="12" fill="{T["bg"]}" stroke="{T["hair"]}"/>')
    svg.add(svg.text(fx + 14, fy + 26, "Findings", "serifi", 16, T["ink"]))
    finds = [("Location", "48.858 N, 2.294 E"), ("Author", "J. Doe"), ("Software", "Lightroom 13.1")]
    svg.css.append("".join(
        f"@keyframes fd{k}{{0%,{8+k*10}%{{opacity:0}}{16+k*10}%,92%{{opacity:1}}100%{{opacity:0}}}}"
        f".fd{k}{{animation:fd{k} {C}s {EASE} infinite both}}"
        f"@keyframes rd{k}{{0%,{50+k*7}%{{transform:scaleX(0)}}{60+k*7}%,92%{{transform:scaleX(1)}}100%{{transform:scaleX(1);opacity:0}}}}"
        f".rd{k}{{transform-box:fill-box;transform-origin:left;animation:rd{k} {C}s {EASE} infinite both}}"
        for k in range(3)))
    for k, (a, b) in enumerate(finds):
        y = fy + 56 + k * 30
        svg.add(f'<g class="fd{k}">' + label(svg, fx + 14, y - 10, a, T, size=9.5)
                + svg.text(fx + 14, y + 4, b, "sans", 11, T["ink"]) + "</g>")
        svg.add(f'<rect x="{fx+12}" y="{y-7}" width="{measure(b, "sans", 11)+5:.0f}" height="14" rx="3" fill="{T["ink"]}" class="rd{k}"/>')
    svg.css.append(f"@keyframes st{{0%,74%{{opacity:0}}80%,92%{{opacity:1}}100%{{opacity:0}}}}.st{{animation:st {C}s {EASE} infinite both}}")
    svg.add(f'<g class="st"><rect x="{fx+12}" y="{fy+168}" width="132" height="22" rx="11" fill="url(#pg)"/>'
            + svg.text(fx + 78, fy + 183, "stripped, losslessly", "sansm", 10, T["bg"], "middle") + "</g>")


def v_pitwall(svg, T):
    raw = [(46, 140), (64, 82), (124, 60), (176, 92), (222, 68), (278, 64), (298, 102), (256, 130), (288, 172),
           (236, 200), (156, 186), (104, 200), (58, 184)]
    d = smooth_d(raw, closed=True)
    svg.add(f'<path d="{d}" stroke="{T["hair2"]}" stroke-width="13" stroke-linejoin="round"/>',
            f'<path d="{d}" stroke="{T["bg2"]}" stroke-width="10.5" stroke-linejoin="round"/>')
    for c, dur, beg in [(T["p1"], 6.4, 0), (T["p2"], 6.6, -0.22), (T["p3"], 6.9, -0.5)]:
        svg.add(f'<circle r="4.5" fill="{c}" stroke="{T["bg2"]}" stroke-width="1.5">'
                f'<animateMotion dur="{dur}s" begin="{beg}s" repeatCount="indefinite" path="{d}" calcMode="spline" '
                f'keyTimes="0;1" keySplines=".3 0 .7 1"/></circle>')
    tx = 326
    svg.add(f'<rect x="{tx}" y="40" width="140" height="166" rx="12" fill="{T["bg"]}" stroke="{T["hair"]}"/>')
    svg.add(svg.text(tx + 16, 68, "Bahrain, 2023", "serifi", 16, T["ink"]))
    svg.add(label(svg, tx + 16, 86, "Classification", T, size=9.5))
    rows = [("1", "Verstappen", T["p1"]), ("2", "Pérez", T["p2"]), ("3", "Alonso", T["p3"])]
    for i, (pos, nm, c) in enumerate(rows):
        y = 116 + i * 24
        svg.add(label(svg, tx + 16, y, pos, T, size=11), f'<circle cx="{tx+34}" cy="{y-4}" r="3.5" fill="{c}"/>',
                svg.text(tx + 44, y, nm, "sans", 11.5, T["ink"]))
    svg.add(label(svg, tx + 16, 192, "21 tables, 10 triggers", T, size=9.5))
    svg.add(svg.text(34, 32, "SELECT * FROM v_race_summary;", "mono", 9.5, T["ink3"]))


def v_kmap(svg, T):
    rnd = random.Random(9)
    names = ["Calculus", "Gradient", "Loss", "Backprop", "Neuron", "Activation", "Weights", "Optimiser",
             "Chain rule", "Overfitting", "Dropout", "Layers", "SGD", "Bias", "ReLU", "Softmax"]
    n = len(names)
    edges = [(0, 1), (0, 8), (8, 3), (1, 3), (2, 1), (2, 3), (3, 6), (4, 5), (4, 6), (4, 13), (5, 14), (5, 15),
             (11, 4), (11, 3), (6, 7), (7, 12), (1, 12), (9, 10), (11, 9), (2, 15), (13, 6)]
    P = [[rnd.uniform(70, 430), rnd.uniform(70, 190)] for _ in range(n)]
    for _ in range(400):
        F = [[0.0, 0.0] for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i != j:
                    dx, dy = P[i][0] - P[j][0], P[i][1] - P[j][1]
                    d2 = dx * dx + dy * dy + 0.01
                    f = 1600 / d2 / math.sqrt(d2)
                    F[i][0] += dx * f
                    F[i][1] += dy * f
        for a, b in edges:
            dx, dy = P[b][0] - P[a][0], P[b][1] - P[a][1]
            d = math.hypot(dx, dy) + 0.01
            f = (d - 70) * 0.08
            for s, k in ((1, a), (-1, b)):
                F[k][0] += s * dx / d * f
                F[k][1] += s * dy / d * f
        for i in range(n):
            F[i][0] += (250 - P[i][0]) * 0.01
            F[i][1] += (132 - P[i][1]) * 0.02
            P[i][0] = min(462, max(38, P[i][0] + max(-4, min(4, F[i][0]))))
            P[i][1] = min(212, max(62, P[i][1] + max(-4, min(4, F[i][1]))))
    deg = [sum(1 for e in edges if i in e) for i in range(n)]
    R = lambda i: 2.5 + deg[i] * 0.9
    for a, b in edges:
        svg.add(f'<line x1="{r1(P[a][0])}" y1="{r1(P[a][1])}" x2="{r1(P[b][0])}" y2="{r1(P[b][1])}" stroke="{T["hair2"]}"/>')
    for i in range(n):
        svg.add(f'<circle cx="{r1(P[i][0])}" cy="{r1(P[i][1])}" r="{R(i):.1f}" fill="{T["bg"]}" stroke="{T["ink3"]}"/>')
    foci = [3, 4, 1]
    C = 13.5
    seg = 100 / len(foci)
    for fi, f in enumerate(foci):
        a, b = fi * seg, (fi + 1) * seg
        svg.css.append(f"@keyframes q{fi}{{0%,{a:.1f}%{{opacity:0}}{a+5:.1f}%,{b-5:.1f}%{{opacity:1}}{b:.1f}%,100%{{opacity:0}}}}"
                       f".q{fi}{{animation:q{fi} {C}s {EASE} infinite both}}")
        g = [f'<g class="q{fi}">']
        placed = [(P[f][0], P[f][1] + 24 + deg[f])]
        for a_, b_ in edges:
            if f in (a_, b_):
                o = b_ if a_ == f else a_
                g.append(f'<line x1="{r1(P[f][0])}" y1="{r1(P[f][1])}" x2="{r1(P[o][0])}" y2="{r1(P[o][1])}" stroke="url(#pg)" stroke-width="1.4"/>')
                g.append(f'<circle cx="{r1(P[o][0])}" cy="{r1(P[o][1])}" r="{R(o):.1f}" fill="{T["bg"]}" stroke="{T["p2"]}"/>')
                lx, ly = P[o][0], P[o][1] - 9 - deg[o]
                if all(abs(lx - a2) > 50 or abs(ly - b2) > 13 for a2, b2 in placed):
                    placed.append((lx, ly))
                    g.append(label(svg, lx, ly, names[o], T, "middle", 10, T["ink2"]))
        g.append(f'<circle cx="{r1(P[f][0])}" cy="{r1(P[f][1])}" r="{R(f)+1.5:.1f}" fill="url(#pg)"/>')
        g.append(svg.text(P[f][0], P[f][1] + 24 + deg[f], names[f], "serifi", 15, T["ink"], "middle"))
        g.append("</g>")
        svg.add(*g)
    svg.add(label(svg, 34, 32, "Neural networks.pdf, 16 concepts", T, size=10.5))


VIZ = dict(tacit=v_tacit, regime=v_regime, unbored=v_unbored, forensics=v_forensics, pitwall=v_pitwall, kmap=v_kmap)


def jobs():
    return [(f"card-{p['key']}", (lambda p: lambda T: frame(T, p, VIZ[p["key"]]))(p)) for p in PROJECTS]

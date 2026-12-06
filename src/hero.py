"""Hero: a silk ribbon of threads. Turbulent on the left, laminar on the right, always moving."""
import math
import random

from kit import Svg, card, grad, r1, smooth_d, wrap

W, H = 1000, 620


def ribbon(svg, T, cy, spread, n, k, seed, x0=-30, x1=W + 30, turb=40.0, amp=26.0, twist=1.15,
           dur=18, width=0.9, draw=True, gid="rg", turb_end=0.55, cls="th"):
    """Threads of a twisting ribbon. Each thread morphs between three states (SMIL), so the motion is fluid."""
    rnd = random.Random(seed)
    params = [[(rnd.uniform(2.0, 5.5), rnd.uniform(0, 6.3), rnd.uniform(0.4, 1.0)) for _ in range(3)] for _ in range(n)]
    phases = [0.0, 1.9, 3.7]
    out = []
    for i in range(n):
        t = i / (n - 1) if n > 1 else 0.5
        states = []
        for s in range(3):
            pts = []
            for j in range(k):
                u = j / (k - 1)
                x = x0 + u * (x1 - x0)
                th = math.pi * u * twist + 0.5 + phases[s] * 0.22
                off = (t - 0.5) * spread * (0.18 + 0.82 * abs(math.cos(th)))
                lam = amp * math.sin(u * math.pi * 2.1 + phases[s]) + amp * 0.45 * math.sin(u * math.pi * 4.3 + phases[s] * 1.7)
                e = max(0.0, 1 - u / turb_end)
                e = e * e * (3 - 2 * e)
                f1, p1_, a1 = params[i][s]
                noise = turb * e * a1 * (math.sin(u * math.pi * 2 * f1 + p1_ + i * 0.37)
                                         + 0.5 * math.sin(u * math.pi * 2 * f1 * 2.3 + p1_ * 1.3))
                pts.append((x, cy + off + lam + noise))
            states.append(smooth_d(pts))
        op = 0.18 + 0.72 * (1 - abs(t - 0.5) * 2) ** 0.9
        delay = 0.15 + t * 0.9
        anim = (f'<animate attributeName="d" dur="{dur}s" repeatCount="indefinite" calcMode="spline" '
                f'keyTimes="0;0.33;0.66;1" keySplines=".45 0 .55 1;.45 0 .55 1;.45 0 .55 1" '
                f'values="{states[0]};{states[1]};{states[2]};{states[0]}"/>')
        extra = f' pathLength="1" class="{cls}" style="animation-delay:{delay:.2f}s"' if draw else ""
        out.append(f'<path d="{states[0]}" stroke="url(#{gid})" stroke-width="{width}" stroke-opacity="{op:.2f}"'
                   f'{extra}>{anim}</path>')
    return out


def build(T, stats):
    svg = Svg(W, H, T, "Shreyas Fegade. Quantitative tools, local-first software and browser apps.")
    grad(svg, "rg", T, 0, 0, W, 0, user=True)
    svg.defs.append(
        f'<radialGradient id="gl" cx="0.62" cy="0.72" r="0.55">'
        f'<stop offset="0" stop-color="{T["p2"]}" stop-opacity="{T["glow"]}"/>'
        f'<stop offset="0.6" stop-color="{T["p3"]}" stop-opacity="{T["glow"]*0.35:.3f}"/>'
        f'<stop offset="1" stop-color="{T["p3"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="fm" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset="0.12" stop-color="#fff"/><stop offset="0.88" stop-color="#fff"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="mk"><rect width="{W}" height="{H}" fill="url(#fm)"/></mask>'
        f'<clipPath id="hc"><rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="28"/></clipPath>'
        f'<filter id="bl" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>')
    svg.add(card(svg, r=28))
    svg.css.append(
        "@keyframes dw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
        ".th{stroke-dasharray:1;animation:dw 2.8s cubic-bezier(.65,0,.35,1) both}"
        "@keyframes up{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}"
        ".u1{animation:up 1.4s cubic-bezier(.2,.7,.2,1) .1s both}.u2{animation:up 1.4s cubic-bezier(.2,.7,.2,1) .3s both}"
        ".u3{animation:up 1.4s cubic-bezier(.2,.7,.2,1) .6s both}.u4{animation:up 1.4s cubic-bezier(.2,.7,.2,1) 1s both}")

    svg.add('<g clip-path="url(#hc)">', f'<rect width="{W}" height="{H}" fill="url(#gl)"/>')
    glow = ribbon(svg, T, 448, 40, 3, 22, 99, turb=10, amp=26, width=26, draw=False)
    svg.add(f'<g filter="url(#bl)" opacity="{0.55 if T["name"] == "dark" else 0.4}">', *glow, "</g>")
    svg.add('<g mask="url(#mk)">', *ribbon(svg, T, 448, 150, 44, 26, 5), "</g>")
    svg.add("</g>")

    svg.add(f'<g class="u1">{svg.text(54, 178, "Shreyas", "serif", 150, T["ink"], ls=-2)}</g>')
    svg.add(f'<g class="u2">{svg.text(178, 300, "Fegade", "serifi", 150, T["ink"], ls=-2)}</g>')
    stmt = "I build quantitative tools, local-first desktop software and apps that run in the browser."
    y = 128
    g = ['<g class="u3">']
    for ln in wrap(stmt, "sansl", 18, 290):
        g.append(svg.text(664, y, ln, "sansl", 18, T["ink2"]))
        y += 28
    g.append(svg.text(664, y + 20, "B.Tech CSE, Manipal University Jaipur", "sans", 14, T["ink3"]))
    g.append(svg.text(664, y + 42, "Class of 2029", "sans", 14, T["ink3"]))
    g.append("</g>")
    svg.add(*g)
    svg.add(f'<g class="u4">{svg.text(56, H - 40, "Portfolio, 2026", "sans", 14, T["ink3"])}'
            f'{svg.spans(W - 56, H - 40, [("Chaos in, ", "serif", T["ink2"]), ("structure out.", "serifi", T["ink"])], 22, anchor="end")}</g>')
    return svg.render()

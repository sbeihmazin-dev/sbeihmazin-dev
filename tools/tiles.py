"""Build the README tiles in assets/ (value, usecases, compare, about).

Run from the repo root:  python3 tools/tiles.py
Needs: pip install fonttools brotli   (used to measure text so lines wrap correctly)

Design: the Dusk theme from Hallmark (slate neutrals, sage and apricot signals),
cleaned with the unslop rules: one tinted neutral ramp, sentence case labels,
weights 400 and 500, no glows, washes, shimmer or looping motion.
Sage means passed or done. Apricot means a human has to act. Nothing else gets color.
The animated control-layer.svg is edited by hand and is not built here.
"""
import base64
import io
import math
import os
from html import escape

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "tools", "fonts")
ASSETS = os.path.join(ROOT, "assets")
W = 880
PAD = 40


# ---------- color: OKLCH tokens from Hallmark Dusk, converted to hex ----------
def oklch(l, c, h):
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
    l_ = l + 0.3963377774 * a + 0.2158037573 * b
    m_ = l - 0.1055613458 * a - 0.0638541728 * b
    s_ = l - 0.0894841775 * a - 1.2914855480 * b
    L, M, S = l_ ** 3, m_ ** 3, s_ ** 3
    rgb = (
        4.0767416621 * L - 3.3077115913 * M + 0.2309699292 * S,
        -1.2684380046 * L + 2.6097574011 * M - 0.3413193965 * S,
        -0.0041960863 * L - 0.7034186147 * M + 1.7076147010 * S,
    )

    def enc(x):
        x = min(max(x, 0), 1)
        return 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055

    return "#" + "".join(f"{round(enc(x) * 255):02x}" for x in rgb)


C = {
    "paper": oklch(0.175, 0.014, 268),
    "paper2": oklch(0.21, 0.016, 268),
    "rule": oklch(0.30, 0.016, 266),
    "ink": oklch(0.96, 0.006, 75),
    "ink2": oklch(0.85, 0.010, 262),
    "muted": oklch(0.70, 0.016, 262),
    "sage": oklch(0.80, 0.07, 160),
    "apricot": oklch(0.83, 0.095, 62),
}


# ---------- fonts: embedded so GitHub renders the same type everywhere ----------
def b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


SANS_B64 = b64(os.path.join(FONTS, "plex-sans.woff2"))
MONO_B64 = b64(os.path.join(FONTS, "plex-mono.woff2"))
_sans = TTFont(os.path.join(FONTS, "plex-sans.woff2"))
_inst = {}


def _font(weight):
    if weight not in _inst:
        _inst[weight] = instancer.instantiateVariableFont(_sans, {"wght": weight}, inplace=False)
    return _inst[weight]


def text_width(s, size, weight=400):
    f = _font(weight)
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(ch), cmap[ord("?")])][0] for ch in s) * size / upm


def wrap(s, size, width, weight=400):
    lines, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if text_width(trial, size, weight) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------- svg pieces ----------
STYLE = (
    "<style>"
    f"@font-face{{font-family:P;src:url(data:font/woff2;base64,{SANS_B64}) format('woff2');font-weight:100 700}}"
    f"@font-face{{font-family:M;src:url(data:font/woff2;base64,{MONO_B64}) format('woff2')}}"
    ".s{font-family:P,'IBM Plex Sans',system-ui,sans-serif}"
    ".m{font-family:M,'IBM Plex Mono',ui-monospace,monospace}"
    "@keyframes up{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
    ".in{animation:up .5s cubic-bezier(.2,.7,.2,1) both}"
    "@media (prefers-reduced-motion:reduce){.in{animation:none}}"
    "</style>"
)


def frame(h, title, label, kicker, heading, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" '
        f'role="img" aria-label="{escape(label)}"><title>{escape(title)}</title>{STYLE}'
        f'<rect width="{W}" height="{h}" rx="16" fill="{C["paper"]}"/>'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="15.5" fill="none" stroke="{C["rule"]}"/>'
        f'<text class="s" x="{PAD}" y="52" font-size="14" font-weight="500" fill="{C["muted"]}">{escape(kicker)}</text>'
        f'<text class="s" x="{PAD}" y="88" font-size="26" font-weight="500" fill="{C["ink"]}">{escape(heading)}</text>'
        f"{body}</svg>"
    )


def lines(x, y, rows, size, fill, lh, weight=400, cls="s", anchor=None):
    a = f' text-anchor="{anchor}"' if anchor else ""
    spans = "".join(f'<tspan x="{x}" y="{y + i * lh}">{escape(r)}</tspan>' for i, r in enumerate(rows))
    w = f' font-weight="{weight}"' if weight != 400 else ""
    return f'<text class="{cls}" font-size="{size}"{w} fill="{fill}"{a}>{spans}</text>'


def hair(x1, y, x2):
    return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{C["rule"]}"/>'


def check(cx, cy, color):
    return (
        f'<path d="M{cx - 5} {cy} l3.5 3.8 l7 -8" fill="none" stroke="{color}" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    )


# ---------- tiles ----------
def ruled_rows(items, top, title_w=230, desc_x=300, gap=22):
    """A ruled list: title in the left column, explanation on the right."""
    out, y = [], top
    for i, (title, desc) in enumerate(items):
        t = wrap(title, 17, title_w, 500)
        d = wrap(desc, 15, W - PAD - desc_x, 400)
        h = max(len(t) * 24, len(d) * 23)
        out.append(
            f'<g class="in" style="animation-delay:{0.08 * i:.2f}s">'
            + hair(PAD, y, W - PAD)
            + lines(PAD, y + gap + 17, t, 17, C["ink"], 24, 500)
            + lines(desc_x, y + gap + 16, d, 15, C["ink2"], 23)
            + "</g>"
        )
        y += gap + h + gap - 6
    out.append(hair(PAD, y, W - PAD))
    return "".join(out), y


def value():
    items = [
        ("Speed without blind trust", "Agents write the code. Scripts, not the agent, decide whether it passes."),
        (
            "An audit trail by default",
            "Every change carries a scoped proposal, a failing test written first, a review note, and a human "
            "approval. That is the evidence a bank's risk and compliance teams ask for.",
        ),
        (
            "Mistakes stopped before they land",
            "Source edits are blocked until a failing test exists, destructive git commands need confirmation, "
            "and agents cannot merge.",
        ),
    ]
    body, y = ruled_rows(items, 120)
    h = y + PAD
    label = "What a bank gets. " + " ".join(f"{t}: {d}" for t, d in items)
    return frame(h, "What a bank gets", label, "The value", "What a bank gets", body)


def usecases():
    cols = [
        (
            "Banks and credit unions",
            "Adopting AI coding agents",
            "Bring agents into engineering under real risk and compliance scrutiny, with evidence for every change.",
        ),
        (
            "Fintech and stablecoin teams",
            "Code that survives due diligence",
            "Payment, ledger, and sanctions code built test-first, ready for a bank's vendor review.",
        ),
        (
            "AI adoption teams",
            "Guardrails that run",
            "Working controls for agentic development, not a policy document nobody enforces.",
        ),
    ]
    colw, gutter = (W - 2 * PAD - 2 * 32) / 3, 32
    out, bottom = [hair(PAD, 120, W - PAD)], 0
    for i, (who, title, desc) in enumerate(cols):
        x = PAD + i * (colw + gutter)
        if i:
            out.append(f'<line x1="{x - gutter / 2}" y1="144" x2="{x - gutter / 2}" y2="__B__" stroke="{C["rule"]}"/>')
        t = wrap(title, 17, colw, 500)
        d = wrap(desc, 15, colw)
        ty = 192
        dy = ty + len(t) * 24 + 10
        out.append(
            f'<g class="in" style="animation-delay:{0.08 * i:.2f}s">'
            f'<text class="s" x="{x}" y="156" font-size="14" font-weight="500" fill="{C["muted"]}">{escape(who)}</text>'
            + lines(x, ty, t, 17, C["ink"], 24, 500)
            + lines(x, dy, d, 15, C["ink2"], 23)
            + "</g>"
        )
        bottom = max(bottom, dy + (len(d) - 1) * 23)
    h = bottom + 48
    body = "".join(out).replace("__B__", str(bottom + 8))
    label = "Who it's for. " + " ".join(f"{w}: {t}. {d}" for w, t, d in cols)
    return frame(h, "Who it's for", label, "Use cases", "Who it's for", body)


def compare():
    rows = [
        ("Rules live in a prompt the agent can ignore or forget", "Rules are enforced by hooks and scripts the agent cannot skip"),
        ('"Done" is whatever the agent says', '"Done" means the verify script exited clean, with its output shown'),
        ("Tests and review happen after the code is written", "Code edits are blocked until a failing test is recorded and approved"),
        ("Agents can push and merge on their own", "Only a human merges, and pushes to main need approval"),
        (
            "Every change gets the same level of trust",
            "Risk-tiered: docs changes move with fewer stops; anything touching money, sanctions, or the ledger stops at human gates",
        ),
        ("Compliance numbers come from memory", "Every regulatory threshold cites its primary source, or the check fails"),
    ]
    mid = 452
    lx, rx = PAD, mid + 52
    lw, rw = mid - PAD - 32, W - PAD - 20 - rx
    out = [
        f'<text class="s" x="{lx}" y="140" font-size="14" font-weight="500" fill="{C["muted"]}">Most AI coding setups</text>',
        f'<text class="s" x="{mid + 24}" y="140" font-size="14" font-weight="500" fill="{C["ink"]}">This control layer</text>',
    ]
    y = 156
    body = []
    for i, (a, b) in enumerate(rows):
        la, lb = wrap(a, 15, lw), wrap(b, 15, rw)
        h = max(len(la), len(lb)) * 22 + 28
        cy = y + h / 2
        top_a = cy - (len(la) - 1) * 11 + 5
        top_b = cy - (len(lb) - 1) * 11 + 5
        body.append(
            f'<g class="in" style="animation-delay:{0.06 * i:.2f}s">'
            + (hair(lx, y, mid - 16) if i else "")
            + (hair(mid + 24, y, W - PAD - 16) if i else "")
            + lines(lx, top_a, la, 15, C["muted"], 22)
            + check(mid + 32, cy, C["sage"])
            + lines(rx, top_b, lb, 15, C["ink"], 22)
            + "</g>"
        )
        y += h
    # one surface step marks the side that matters: no tint, no glow
    panel = (
        f'<rect x="{mid + 8}" y="{116}" width="{W - PAD - mid - 8}" height="{y - 116 + 8}" rx="12" '
        f'fill="{C["paper2"]}" stroke="{C["rule"]}"/>'
    )
    out = [panel] + out + body
    h = y + 8 + PAD
    label = "Why it's different: enforced, not requested. " + " ".join(
        f"Most AI coding setups: {a}. This control layer: {b}." for a, b in rows
    )
    return frame(h, "Enforced, not requested", label, "Why it's different", "Enforced, not requested", "".join(out))


def about():
    eras = [
        ("2016 to 2021", "Inside banks", "Wells Fargo, Bank of the West, and U.S. Bank, from the teller line to advising business clients on cash management and payments."),
        ("2021 to 2026", "Selling to banks", "Alkami, Amount, and Array: digital banking, lending, and identity platforms, through risk, compliance, legal, and procurement review."),
        ("Now", "Building for banks", "Stablecoin settlement infrastructure with non-custodial design, fail-closed sanctions screening, and a double-entry ledger. Plus this control layer."),
    ]
    colw, gutter = (W - 2 * PAD - 2 * 32) / 3, 32
    line_y = 140
    out = [f'<line x1="{PAD}" y1="{line_y}" x2="{W - PAD}" y2="{line_y}" stroke="{C["rule"]}" stroke-width="2"/>']
    bottom = 0
    for i, (years, title, desc) in enumerate(eras):
        x = PAD + i * (colw + gutter)
        now = i == len(eras) - 1
        dot = (
            f'<circle cx="{x + 5}" cy="{line_y}" r="5" fill="{C["sage"] if now else C["paper"]}" '
            f'stroke="{C["sage"] if now else C["muted"]}" stroke-width="1.5"/>'
        )
        d = wrap(desc, 15, colw)
        out.append(
            f'<g class="in" style="animation-delay:{0.08 * i:.2f}s">{dot}'
            f'<text class="m" x="{x}" y="{line_y + 32}" font-size="13" fill="{C["sage"] if now else C["muted"]}">{escape(years)}</text>'
            + lines(x, line_y + 60, [title], 17, C["ink"], 24, 500)
            + lines(x, line_y + 90, d, 15, C["ink2"], 23)
            + "</g>"
        )
        bottom = max(bottom, line_y + 90 + (len(d) - 1) * 23)
    tools = ["Claude Code", "OpenAI Codex", "GitHub Copilot", "CodeRabbit", "ChatGPT", "Obsidian"]
    ty = bottom + 44
    out.append(hair(PAD, ty - 22, W - PAD))
    out.append(
        f'<text class="s" x="{PAD}" y="{ty + 8}" font-size="14" font-weight="500" fill="{C["muted"]}">AI toolkit</text>'
        f'<text class="s" x="{PAD + 120}" y="{ty + 8}" font-size="15" fill="{C["ink2"]}">{escape(", ".join(tools))}</text>'
    )
    h = ty + 8 + PAD
    label = "About me: ten years on both sides of the table. " + " ".join(
        f"{t}, {y}: {d}" for y, t, d in eras
    ) + " AI toolkit: " + ", ".join(tools) + "."
    return frame(h, "Ten years on both sides of the table", label, "About me", "Ten years on both sides of the table", "".join(out))


if __name__ == "__main__":
    for name, fn in [("value", value), ("usecases", usecases), ("compare", compare), ("about", about)]:
        with open(os.path.join(ASSETS, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote assets/" + name + ".svg")
    print("palette", C)

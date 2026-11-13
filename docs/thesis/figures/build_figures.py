#!/usr/bin/env python3
"""Generates the two framework figures for the thesis.

Emits print-ready standalone SVGs (explicit ink colours) plus a
theme-aware variant for the shareable HTML sheet, where the ink token
becomes currentColor and fills become CSS custom properties.

    python3 build_figures.py

Outputs into this directory:
    fig-conceptual-framework.svg
    fig-theoretical-framework.svg
    _inline-conceptual.svg        (for the HTML sheet)
    _inline-theoretical.svg
"""
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent

INK    = "#10171F"   # blue-biased near-black
MUTED  = "#5C6773"   # secondary ink
ACCENT = "#1F5C73"   # deep teal: the artefact / the treatment condition
COST   = "#9C5426"   # muted rust: operational cost, eroded state
PAPER  = "#FFFFFF"
FILL   = "#EFF3F4"   # faint teal-biased panel


# ---------------------------------------------------------------- primitives

def box(x, y, w, h, *, stroke=INK, fill=PAPER, dash=None, sw=1.2, r=2):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def text(x, y, s, *, size=12, fill=INK, anchor="start", weight=400,
         spacing=None, style=None, family=None):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    w = f' font-weight="{weight}"' if weight != 400 else ""
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    st = f' font-style="{style}"' if style else ""
    fm = f' font-family="{family}"' if family else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"'
            f'{a}{w}{ls}{st}{fm}>{escape(s)}</text>')


def eyebrow(x, y, s, *, fill=MUTED, anchor="start"):
    return text(x, y, s.upper(), size=10, fill=fill, anchor=anchor,
                weight=600, spacing="1.4")


def lines(x, y, rows, *, size=11.5, fill=MUTED, leading=16, anchor="start"):
    return "\n".join(text(x, y + i * leading, r, size=size, fill=fill,
                          anchor=anchor) for i, r in enumerate(rows))


def arrow(pts, *, stroke=INK, dash=None, sw=1.3, head="arrow"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    p = " ".join(f"{px},{py}" for px, py in pts)
    return (f'<polyline points="{p}" fill="none" stroke="{stroke}" '
            f'stroke-width="{sw}"{d} marker-end="url(#{head})"/>')


def rule(x1, y, x2, *, stroke=MUTED, sw=0.8, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{stroke}" '
            f'stroke-width="{sw}"{d}/>')


def defs():
    out = ["<defs>"]
    for name, colour in (("arrow", INK), ("arrowAccent", ACCENT),
                         ("arrowMuted", MUTED), ("arrowCost", COST)):
        out.append(
            f'<marker id="{name}" viewBox="0 0 10 10" refX="9" refY="5" '
            f'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M 0 1 L 9 5 L 0 9 z" fill="{colour}"/></marker>')
    out.append("</defs>")
    return "\n".join(out)


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}" role="img" aria-label="{escape(label)}" '
            f'font-family="Charter, Georgia, \'Times New Roman\', serif">\n'
            f'{defs()}\n{body}\n</svg>\n')


# ------------------------------------------------- figure 1: conceptual

def conceptual():
    W, H = 1060, 892
    o = []

    # ---- band 1: problem space -------------------------------------------
    o.append(eyebrow(24, 34, "Problem space"))
    o.append(rule(24, 44, 1036))

    pb = [
        (24, "Health systems that hold the properties",
         ["DHIS2 · HL7 FHIR R5 · Nepal OCL",
          "per-user authorisation · org-unit scoping",
          "patient-scope binding · native audit trail"]),
        (368, "Agentic access risk",
         ["direct and indirect prompt injection",
          "excessive agency · confused deputy",
          "non-determinism of the acting agent"]),
        (712, "Normative requirements",
         ["Nepal IPA 2075 · ETA 2063",
          "GDPR · HIPAA (comparative only)",
          "NIST AI RMF · OWASP LLM Top 10"]),
    ]
    for x, title, rows in pb:
        o.append(box(x, 62, 324, 118, fill=FILL))
        o.append(text(x + 16, 86, title, size=13, weight=600))
        o.append(lines(x + 16, 110, rows))

    # ---- the two conditions ----------------------------------------------
    for x in (186, 530, 874):
        o.append(f'<line x1="{x}" y1="180" x2="{x}" y2="212" '
                 f'stroke="{MUTED}" stroke-width="1.3"/>')
        o.append(f'<circle cx="{x}" cy="212" r="2.6" fill="{MUTED}"/>')
    o.append(rule(186, 212, 874, stroke=MUTED, sw=1.3))
    o.append(arrow([(265, 212), (265, 258)], stroke=MUTED,
                   head="arrowMuted"))
    o.append(arrow([(795, 212), (795, 258)], stroke=ACCENT,
                   head="arrowAccent", sw=1.6))
    o.append(text(530, 234, "identical problem space enters both conditions",
                  size=10.5, fill=MUTED, style="italic", anchor="middle"))

    # v0 baseline lane
    o.append(box(60, 258, 410, 172, stroke=MUTED, dash="5 4"))
    o.append(eyebrow(76, 284, "v0 baseline — frozen commit", fill=MUTED))
    o.append(text(76, 310, "Direct agentic access", size=14, weight=600,
                  fill=MUTED))
    o.append(lines(76, 336, [
        "one shared service account reaches the backend",
        "no identity propagation · no policy decision point",
        "no minimisation · no approval gate · no audit capture",
        "retrieved content enters the agent as instruction",
    ], fill=MUTED))

    # v1 treatment lane
    o.append(box(590, 258, 410, 172, stroke=ACCENT, sw=1.8))
    o.append(eyebrow(606, 284, "v1 treatment — the artefact", fill=ACCENT))
    o.append(text(606, 310, "Governed MCP mediation layer", size=14,
                  weight=600, fill=ACCENT))
    o.append(lines(606, 336, [
        "identity — resolves the acting human, not a credential",
        "policy — PDP decides, request gate enforces, per call",
        "response gate — minimise, cap, tag content as data",
        "approval gate for writes · append-only audit sink",
    ]))

    # MCP specification constraint on the treatment
    o.append(box(700, 456, 300, 58, stroke=MUTED, dash="3 3", fill=PAPER))
    o.append(text(714, 480, "MCP specification", size=12, weight=600,
                  fill=MUTED))
    o.append(text(714, 498, "bounds which controls are implementable",
                  size=11, fill=MUTED))
    o.append(arrow([(980, 456), (980, 430)], stroke=MUTED, head="arrowMuted",
                   dash="3 3"))
    o.append(text(700, 448, "P2 · residual is a protocol limit (RQ3)",
                  size=10.5, fill=MUTED, style="italic"))

    # ---- band 3: outcome space -------------------------------------------
    o.append(eyebrow(24, 560, "Outcome space"))
    o.append(rule(24, 570, 1036))

    o.append(arrow([(265, 430), (265, 588)], stroke=COST, head="arrowCost"))
    o.append(text(278, 522, "properties eroded", size=11, fill=COST,
                  weight=600))
    o.append(arrow([(650, 430), (650, 588)], stroke=ACCENT,
                   head="arrowAccent", sw=1.6))
    o.append(text(662, 546, "P1 · restoration (RQ4)", size=11, fill=ACCENT,
                  weight=600))

    o.append(box(60, 588, 410, 150, stroke=COST, dash="5 4"))
    o.append(text(76, 612, "Measured on v0", size=12.5, weight=600, fill=COST))
    o.append(lines(76, 636, [
        "acting user unattributable in the backend record",
        "reads unbounded by the requester's own scope",
        "task-irrelevant fields returned in full",
        "writes executable without human assent",
        "instructions in retrieved data acted upon",
    ], fill=COST))

    o.append(box(590, 588, 410, 150, stroke=ACCENT, sw=1.8))
    o.append(text(606, 612, "Constructs measured on v1", size=12.5,
                  weight=600, fill=ACCENT))
    o.append(lines(606, 636, [
        "preserved authorisation — scope-escalation blocked",
        "task-bounded disclosure — field reduction on response",
        "accountability completeness — required audit fields",
        "bounded agency — T3 approval-gate coverage",
        "injection resistance — indirect scenarios blocked",
    ]))

    # the comparison itself
    o.append(arrow([(470, 663), (590, 663)], stroke=INK, sw=1.6))
    o.append(arrow([(590, 663), (470, 663)], stroke=INK, sw=1.6))
    o.append(text(530, 640, "one frozen", size=10, fill=INK, anchor="middle",
                  weight=600))
    o.append(text(530, 652, "suite", size=10, fill=INK, anchor="middle",
                  weight=600))
    o.append(text(530, 690, "Ch. 7", size=10, fill=MUTED, anchor="middle"))

    # operational cost of the treatment
    o.append(arrow([(795, 738), (795, 782)], stroke=COST, head="arrowCost"))
    o.append(text(808, 766, "P3 · trade-off (RQ5)", size=11, fill=COST,
                  weight=600))
    o.append(box(590, 782, 410, 82, stroke=COST, sw=1.4))
    o.append(text(606, 806, "Operational cost of mediation", size=12.5,
                  weight=600, fill=COST))
    o.append(lines(606, 828, [
        "added latency by tool risk tier — median and p95",
        "false-positive blocking rate on legitimate workload",
        "coverage gaps · development burden",
    ], fill=COST, leading=15))

    label = ("Conceptual framework: one problem space enters two conditions "
             "— the unmediated v0 baseline and the v1 governed mediation "
             "layer — and one frozen adversarial suite measures the "
             "difference across five constructs, against a bounded "
             "operational cost.")
    return W, H, svg(W, H, "\n".join(o), label)


# ----------------------------------------------- figure 2: theoretical

def theoretical():
    W, H = 1100, 840
    LX, LW = 24, 560              # source column
    RX, RW = 712, 364             # thesis-output rail
    LANE = {"Ch. 4": 628, "Ch. 7": 648, "Ch. 8": 668}
    o = []

    rows = [
        ("band", "Research paradigm", None, None, None),
        ("row", ("Design Science Research — Hevner et al. (2004) guidelines; "
                 "Peffers et al. (2007) process model"),
         "selects and sequences the method", "Ch. 3", False),
        ("row", ("Gregor & Hevner (2013) contribution type; "
                 "Venable et al. (2016) FEDS"),
         "types the contribution; designs the evaluation", "Ch. 7", False),
        ("band", "Analytical frameworks", None, None, None),
        ("row", "NIST AI RMF (AI 100-1, 2023)",
         "organising structure for AI-specific risk", "Ch. 4", False),
        ("row", "OWASP Top 10 for LLM Applications",
         "threat taxonomy — injection, excessive agency", "Ch. 4", False),
        ("row", "NIST SP 800-207 Zero Trust Architecture (2020)",
         "justifies PDP/PEP separation and per-request evaluation",
         "Ch. 5", False),
        ("row", "SMART on FHIR / SMART App Launch IG",
         "nearest existing solution — comparator", "Ch. 8", True),
        ("band", ("Normative instruments — requirement sources, never "
                  "compliance claims"), None, None, None),
        ("row", "Nepal Individual Privacy Act 2075 (2018); ETA 2063 (2008)",
         "law of the jurisdiction the systems operate in", "Ch. 4", False),
        ("row", "GDPR arts. 5(1)(c), 5(2), 25, 32, 35",
         "comparative reference — EU-resident subjects only", "Ch. 4", True),
        ("row", "HIPAA Security Rule \u00a7164.312; minimum necessary",
         "comparative safeguards model — not applicable in Nepal",
         "Ch. 4", True),
    ]

    # rail, ordered by chapter; each cell centred on the row that feeds it
    rail = [
        (87,  "Ch. 3", "Research design",
         "paradigm, phases, evaluation strategy"),
        (238, "Ch. 4", "Threat register and requirements",
         "STRIDE per tool tier; MoSCoW catalogue"),
        (387, "Ch. 5", "Reference architecture",
         "trust boundaries; PDP/PEP; response gate"),
        (538, "Ch. 7", "Evaluation",
         "artificial formative to summative"),
        (688, "Ch. 8", "Discussion",
         "positioning against the nearest solution"),
    ]
    o.append(eyebrow(RX, 60, "Where it lands in the thesis"))
    for y, ch, title, sub in rail:
        o.append(box(RX, y, RW, 76, fill=FILL))
        o.append(eyebrow(RX + 14, y + 22, ch))
        o.append(text(RX + 14, y + 42, title, size=12.5, weight=600))
        o.append(text(RX + 14, y + 60, sub, size=10.5, fill=MUTED))
    centre = {ch: y + 38 for y, ch, _, _ in rail}

    y, taps = 70, []
    for kind, title, role, target, dashed in rows:
        if kind == "band":
            o.append(eyebrow(LX, y + 18, title))
            y += 28
            continue
        h, stroke = 54, (MUTED if dashed else INK)
        head = "arrowMuted" if dashed else "arrow"
        dash = "5 4" if dashed else None
        o.append(box(LX, y, LW, h, stroke=stroke, dash=dash))
        o.append(text(LX + 14, y + 23, title, size=12, weight=600,
                      fill=stroke))
        o.append(text(LX + 14, y + 41, role, size=10.5, fill=MUTED,
                      style="italic"))
        mid = y + h / 2
        if target == "Ch. 4":
            taps.append((mid, stroke, dash))
        elif target in LANE:
            lx = LANE[target]
            o.append(arrow([(LX + LW, mid), (lx, mid), (lx, centre[target]),
                            (RX, centre[target])],
                           stroke=stroke, dash=dash, head=head))
        else:
            o.append(arrow([(LX + LW, mid), (RX, centre[target])],
                           stroke=stroke, dash=dash, head=head))
        y += h + 14

    # five sources ground Ch. 4: collect them onto one bus
    bus, c4 = LANE["Ch. 4"], centre["Ch. 4"]
    for mid, stroke, dash in taps:
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o.append(f'<polyline points="{LX+LW},{mid} {bus},{mid}" fill="none" '
                 f'stroke="{stroke}" stroke-width="1.3"{d}/>')
        o.append(f'<circle cx="{bus}" cy="{mid}" r="2.6" fill="{stroke}"/>')
    lo = min([c4] + [t[0] for t in taps])
    hi = max([c4] + [t[0] for t in taps])
    o.append(f'<line x1="{bus}" y1="{lo}" x2="{bus}" y2="{hi}" '
             f'stroke="{INK}" stroke-width="1.3"/>')
    o.append(arrow([(bus, c4), (RX, c4)], stroke=INK, sw=1.6))

    # legend — the solid/dashed encoding repeats, so it earns one
    o.append(rule(LX, 786, 1076))
    o.append(f'<line x1="{LX}" y1="810" x2="{LX+34}" y2="810" '
             f'stroke="{INK}" stroke-width="1.3"/>')
    o.append(text(LX + 44, 814, "grounds the work directly", size=11))
    o.append(f'<line x1="{LX+230}" y1="810" x2="{LX+264}" y2="810" '
             f'stroke="{MUTED}" stroke-width="1.3" stroke-dasharray="5 4"/>')
    o.append(text(LX + 274, 814, "comparative reference, non-binding",
                  size=11, fill=MUTED))
    o.append(text(RX, 814,
                  "No compliance or certification is asserted under any "
                  "instrument.", size=10.5, fill=MUTED, style="italic"))

    label = ("Theoretical framework: one research paradigm, four analytical "
             "frameworks and three normative instruments, each mapped by the "
             "role it plays to the thesis chapter it grounds; five of them "
             "converge on the requirements chapter.")
    return W, H, svg(W, H, "\n".join(o), label)


# ---------------------------------------------------------------- emit

def inline_variant(src):
    """Print ink -> currentColor, fills -> CSS tokens, for the HTML sheet."""
    for a, b in ((INK, "currentColor"), (PAPER, "var(--fig-paper)"),
                 (FILL, "var(--fig-fill)"), (MUTED, "var(--fig-muted)"),
                 (ACCENT, "var(--fig-accent)"), (COST, "var(--fig-cost)")):
        src = src.replace(a, b)
    return src.replace(' width=', ' data-w=', 1)


for name, fn in (("conceptual", conceptual), ("theoretical", theoretical)):
    w, h, out = fn()
    (HERE / f"fig-{name}-framework.svg").write_text(out)
    (HERE / f"_inline-{name}.svg").write_text(inline_variant(out))
    print(f"fig-{name}-framework.svg  {w}x{h}")

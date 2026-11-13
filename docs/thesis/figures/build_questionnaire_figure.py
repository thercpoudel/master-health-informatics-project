#!/usr/bin/env python3
"""Generates the study-and-questionnaire overview figure for the thesis.

Shares its drawing primitives with build_figures.py.

    python3 build_questionnaire_figure.py

Outputs into this directory:
    fig-questionnaire-framework.svg
"""
from build_figures import (
    ACCENT,
    FILL,
    HERE,
    INK,
    MUTED,
    PAPER,
    arrow,
    box,
    eyebrow,
    lines,
    svg,
    text,
)

W, H = 1100, 690

PHASES = [
    ("1  Problem", "Agent access loses controls"),
    ("2  Design", "Threats, requirements, architecture"),
    ("3  Build", "Governance layer (v1)"),
    ("4  Evaluate", "Two kinds of evidence"),
    ("5  Communicate", "Thesis and presentation"),
]

# Title, question count, what the section asks. Counts match the questionnaire.
SECTIONS = [
    ("1  Condition", 7, "Is the problem real?"),
    ("2  Technology", 7, "Would the design work?"),
    ("3  Value", 6, "Is it worth the cost?"),
    ("4  Adopters", 6, "Would staff accept it?"),
    ("5  Organization", 6, "Could organizations run it?"),
    ("6  Wider system", 6, "Do law and policy support it?"),
    ("7  Embedding", 5, "Could it last over time?"),
    ("8  Overall", 12, "Complexity and viability"),
]


def phases():
    out = [eyebrow(25, 30, "Whole study: Design Science Research")]
    bw, gap, y = 190, 25, 44
    for i, (title, note) in enumerate(PHASES):
        x = 25 + i * (bw + gap)
        evaluate = i == 3
        out.append(box(x, y, bw, 62, stroke=ACCENT if evaluate else INK,
                       fill=FILL if evaluate else PAPER))
        out.append(text(x + bw / 2, y + 26, title, size=14, anchor="middle",
                        weight=600))
        out.append(text(x + bw / 2, y + 46, note, size=11, fill=MUTED,
                        anchor="middle"))
        if i < len(PHASES) - 1:
            out.append(arrow([(x + bw, y + 31), (x + bw + gap, y + 31)]))
    return "\n".join(out)


def technical():
    x, y, w = 25, 165, 280
    out = [
        box(x, y, w, 400),
        eyebrow(x + 18, y + 28, "Technical evaluation"),
        text(x + 18, y + 54, "Main evidence · RQ4, RQ5", size=15, weight=600),
        text(x + 18, y + 84, "One frozen test suite, run on both:", size=12,
             fill=MUTED),
        box(x + 18, y + 98, w - 36, 56),
        text(x + 34, y + 122, "v0 baseline", size=13.5, weight=600),
        text(x + 34, y + 141, "Server without governance", size=11.5,
             fill=MUTED),
        box(x + 18, y + 166, w - 36, 56, stroke=ACCENT, fill=FILL),
        text(x + 34, y + 190, "v1 treatment", size=13.5, weight=600,
             fill=ACCENT),
        text(x + 34, y + 209, "v0 plus the governance layer", size=11.5,
             fill=MUTED),
        text(x + 18, y + 256, "Measures", size=12.5, weight=600),
        lines(x + 18, y + 280, ["Attacks blocked", "Audit completeness",
                                "Added latency", "False-positive blocking"],
              size=12.5, leading=22),
    ]
    return "\n".join(out)


def survey():
    x, y, w = 335, 165, 740
    cw, gap, left = 168, 14, x + 16
    out = [
        box(x, y, w, 400, stroke=ACCENT, sw=1.6),
        eyebrow(x + 18, y + 28, "Questionnaire (NASSS framework)", fill=ACCENT),
        text(x + 18, y + 54, "Supporting evidence · RQ6 · 62 questions",
             size=15, weight=600),
        text(x + w - 18, y + 54, "Informed opinion, not validation", size=12,
             fill=MUTED, anchor="end"),
        box(left, y + 70, 714, 34, fill=FILL),
        text(left + 357, y + 92,
             "Students and digital health professionals in Nepal  ·  "
             "Section A: respondent profile, 7 questions",
             size=12, anchor="middle"),
    ]
    for i, (title, count, ask) in enumerate(SECTIONS):
        cx = left + (i % 4) * (cw + gap)
        cy = y + 118 + (i // 4) * 110
        overall = i == len(SECTIONS) - 1
        out.append(box(cx, cy, cw, 98, stroke=INK if overall else ACCENT,
                       fill=FILL if overall else PAPER))
        out.append(text(cx + 12, cy + 26, title, size=13.5, weight=600))
        out.append(text(cx + 12, cy + 48, f"{count} questions", size=11.5,
                        fill=ACCENT, weight=600))
        out.append(text(cx + 12, cy + 72, ask, size=11, fill=MUTED))
    out.append(text(x + w / 2, y + 366,
                    "Analysis: frequencies, students compared with "
                    "professionals, open answers coded to the seven domains",
                    size=12, fill=MUTED, anchor="middle"))
    return "\n".join(out)


def links():
    down = 765
    return "\n".join([
        arrow([(down, 106), (down, 165)], stroke=ACCENT, head="arrowAccent"),
        arrow([(down, 135), (165, 135), (165, 165)], stroke=ACCENT,
              head="arrowAccent"),
        arrow([(165, 565), (165, 610)]),
        arrow([(705, 565), (705, 610)]),
    ])


def conclusion():
    return "\n".join([
        box(25, 610, 1050, 58, fill=FILL),
        text(550, 635, "Discussion and conclusion", size=14, anchor="middle",
             weight=600),
        text(550, 654, "Is the design effective, at what cost, and could it "
             "work in Nepal?", size=12, fill=MUTED, anchor="middle"),
    ])


def main():
    body = "\n".join([
        f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
        phases(), technical(), survey(), links(), conclusion(),
    ])
    label = ("Design Science Research study with a technical evaluation as "
             "main evidence and a 62-question NASSS questionnaire as "
             "supporting evidence")
    path = HERE / "fig-questionnaire-framework.svg"
    path.write_text(svg(W, H, body, label), encoding="utf-8")
    print("wrote", path.name)


if __name__ == "__main__":
    main()

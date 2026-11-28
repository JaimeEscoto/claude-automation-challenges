"""Generate one English challenge-guide PDF per automation project.

Usage (from the repository root):
    pip install reportlab
    python tools/build_guides.py            # writes <slug>/<slug>-challenge-guide.pdf

All guide text lives in tools/guides.json. Paragraph fields accept ReportLab
mini-markup (<b>, <i>, &amp;); prompt and code fields are plain text.
"""
import os
import sys
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

import json

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "guides.json"), encoding="utf-8") as fh:
    _DATA = json.load(fh)
COMMON_HOW_TO = _DATA["common"]
PROJECTS = _DATA["projects"]
for _i, _p in enumerate(PROJECTS, 1):
    _p["number"] = _i
    _p["total"] = len(PROJECTS)

OUT_ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)

ACCENT = colors.HexColor("#3B4BC8")
ACCENT_SOFT = colors.HexColor("#EEF0FB")
INK = colors.HexColor("#1F2330")
MUTED = colors.HexColor("#5B6170")
CODE_BG = colors.HexColor("#F5F5F2")
RULE = colors.HexColor("#D9DBE3")

ss = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("t", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=26,
                            leading=30, textColor=INK, alignment=TA_LEFT, spaceAfter=4),
    "tag": ParagraphStyle("tag", fontName="Helvetica-Bold", fontSize=9, textColor=ACCENT,
                          leading=12, spaceAfter=6),
    "sub": ParagraphStyle("sub", fontName="Helvetica", fontSize=12.5, leading=17,
                          textColor=MUTED, spaceAfter=14),
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=16, leading=20,
                         textColor=INK, spaceBefore=16, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=12.5, leading=16,
                         textColor=ACCENT, spaceBefore=12, spaceAfter=5),
    "body": ParagraphStyle("b", fontName="Helvetica", fontSize=10, leading=14.5,
                           textColor=INK, spaceAfter=6),
    "bullet": ParagraphStyle("bl", fontName="Helvetica", fontSize=10, leading=14,
                             textColor=INK, leftIndent=14, bulletIndent=3, spaceAfter=2),
    "plabel": ParagraphStyle("pl", fontName="Helvetica-Bold", fontSize=8, leading=10,
                             textColor=ACCENT),
    "prompt": ParagraphStyle("pr", fontName="Helvetica", fontSize=9.5, leading=13.5,
                             textColor=INK),
    "code": ParagraphStyle("c", fontName="Courier", fontSize=8.5, leading=11, textColor=INK),
    "meta_k": ParagraphStyle("mk", fontName="Helvetica-Bold", fontSize=9, leading=12,
                             textColor=MUTED),
    "meta_v": ParagraphStyle("mv", fontName="Helvetica", fontSize=9.5, leading=13,
                             textColor=INK),
    "check": ParagraphStyle("ck", fontName="Helvetica", fontSize=9.5, leading=13.5,
                            textColor=INK, leftIndent=16, bulletIndent=2, spaceAfter=2,
                            bulletFontName="ZapfDingbats", bulletFontSize=9, bulletColor=ACCENT),
}
CONTENT_W = letter[0] - 1.6 * inch


def p(text, style="body"):
    return Paragraph(text, S[style])


def bullets(items, style="bullet", mark="•"):
    return [Paragraph(t, S[style], bulletText=mark) for t in items]


def prompt_box(label, text):
    rows = [[p(label, "plabel")]]
    for para in text.strip().split("\n\n"):
        rows.append([Paragraph(escape(para).replace("\n", "<br/>"), S["prompt"])])
    t = Table(rows, colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ACCENT_SOFT),
        ("LINEBEFORE", (0, 0), (0, -1), 3, ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 9),
    ]))
    return t


def code_box(text):
    t = Table([[Preformatted(text.strip("\n"), S["code"])]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
        ("BOX", (0, 0), (-1, -1), 0.5, RULE),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def meta_table(meta):
    rows = [[p(k, "meta_k"), p(v, "meta_v")] for k, v in meta]
    t = Table(rows, colWidths=[1.3 * inch, CONTENT_W - 1.3 * inch])
    t.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.8, INK),
        ("LINEBELOW", (0, -1), (-1, -1), 0.8, INK),
        ("LINEBELOW", (0, 0), (-1, -2), 0.3, RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
    ]))
    return t


def footer(name):
    def draw(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.5)
        canvas.line(0.8 * inch, 0.6 * inch, letter[0] - 0.8 * inch, 0.6 * inch)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(0.8 * inch, 0.42 * inch, f"{name}  ·  Automation Challenge with Claude")
        canvas.drawRightString(letter[0] - 0.8 * inch, 0.42 * inch, f"Page {doc.page}")
        canvas.setFillColor(ACCENT)
        canvas.rect(0, letter[1] - 0.18 * inch, letter[0], 0.18 * inch, stroke=0, fill=1)
        canvas.restoreState()
    return draw


def build(pr):
    folder = os.path.join(OUT_ROOT, pr["slug"])
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"{pr['slug']}-challenge-guide.pdf")
    doc = SimpleDocTemplate(path, pagesize=letter, leftMargin=0.8 * inch, rightMargin=0.8 * inch,
                            topMargin=0.85 * inch, bottomMargin=0.85 * inch,
                            title=f"{pr['name']} - Automation Challenge", author="Claude",
                            subject=pr["tagline"])
    st = []
    st.append(p(f"AUTOMATION CHALLENGE {pr['number']} OF {pr.get('total', 5)}", "tag"))
    st.append(p(pr["name"], "title"))
    st.append(p(pr["tagline"], "sub"))
    st.append(meta_table(pr["meta"]))
    st.append(Spacer(1, 10))

    # How to use
    st.append(p("How to use this guide", "h1"))
    for para in COMMON_HOW_TO["intro"]:
        st.append(p(para))
    st.extend(bullets(COMMON_HOW_TO["steps"], mark="→"))

    # 1. Functionality
    st.append(p("1. What you will build", "h1"))
    for para in pr["overview"]:
        st.append(p(para))
    st.append(p("Core features", "h2"))
    st.extend(bullets(pr["features"]))
    if pr.get("example"):
        st.append(p(pr["example"]["title"], "h2"))
        st.append(code_box(pr["example"]["code"]))
    st.append(p("Prerequisites", "h2"))
    st.extend(bullets(pr["prereqs"]))

    # 2. Planning
    st.append(PageBreak())
    st.append(p("2. Plan the work with Claude", "h1"))
    st.append(p("Start a fresh Claude Code session inside an empty project folder and paste the prompt "
                "below. Claude will not write code yet; it produces a <b>PLAN.md</b> that breaks the "
                "project into small, testable tasks. Read the plan, ask Claude to adjust anything you "
                "disagree with, and only then move on."))
    st.append(prompt_box("PLANNING PROMPT", pr["plan_prompt"]))
    st.append(Spacer(1, 6))
    st.append(p("Expected task breakdown", "h2"))
    st.append(p("Your PLAN.md may differ slightly. The execution prompts in the next section assume "
                "roughly these tasks:"))
    st.extend(bullets([f"<b>Task {i}:</b> {t['title']}" for i, t in enumerate(pr["tasks"], 1)],
                      mark="•"))

    # 3. Execution
    st.append(p("3. Execute the tasks", "h1"))
    st.append(p("Run one prompt at a time. After each one, check the <i>Done when</i> list yourself "
                "before continuing. If something is off, describe what you see to Claude and let it "
                "fix it inside the same task."))
    for i, t in enumerate(pr["tasks"], 1):
        head = [p(f"Task {i} — {t['title']}", "h2"), p(t["goal"])]
        st.append(KeepTogether(head + [prompt_box(f"EXECUTION PROMPT · TASK {i}", t["prompt"])]))
        st.append(Spacer(1, 4))
        st.append(p("<b>Done when</b>", "body"))
        st.extend(bullets(t["done"], style="check", mark="\u2713"))
        st.append(Spacer(1, 6))

    # 4. Final check
    st.append(p("4. Final acceptance checklist", "h1"))
    st.extend(bullets(pr["acceptance"], style="check", mark="\u2713"))
    st.append(p("Review prompt", "h2"))
    st.append(p("When every task is done, ask Claude for an independent review pass:"))
    st.append(prompt_box("REVIEW PROMPT", pr.get("review_prompt", COMMON_HOW_TO["review_prompt"])))

    # 5. Stretch
    st.append(p("5. Stretch challenges", "h1"))
    st.append(p("Finished early? Pick one or more of these and repeat the cycle: ask Claude to add the "
                "feature to PLAN.md first, then execute it task by task."))
    st.extend(bullets(pr["stretch"]))

    st.append(p("Tips for working with Claude", "h1"))
    st.extend(bullets(COMMON_HOW_TO["tips"] + pr.get("tips", [])))

    doc.build(st, onFirstPage=footer(pr["name"]), onLaterPages=footer(pr["name"]))
    return path


if __name__ == "__main__":
    for pr in PROJECTS:
        print(build(pr))

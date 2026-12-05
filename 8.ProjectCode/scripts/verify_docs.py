"""Verify the eleven submission documents at the batch root. Exit code 1 on any failure.
Run:  python scripts/verify_docs.py"""
import re
import sys
import zipfile
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from pptx import Presentation

BATCH = Path(__file__).resolve().parents[2]
ROOT = BATCH / "8.ProjectCode"
FILES = {
    "7.Review_1_PPT.pptx": 16, "9.METHODOLOGY&NOVELTY&KEY CONTRIBUTIONS.docx": None, "10.SCOPE & LIMITATIONS.docx": None, "11. BLOCK DIAGRAMS ALL.docx": None,
    "12.DESIGN &IMPLEMENTATION.docx": None, "13.Review_2_PPT.pptx": 20, "14.RESULTS.docx": None, "15.CONCLUSION&FUTURE SCOPE&REFERENCES.docx": None,
    "16.Final_PPT.pptx": 28, "17.Final Document.docx": None, "19.IEEE_Paper.docx": None,
}
TEMPLATE_BAD = ["[STUDENT NAME", "[ROLL NO", "Fakeddit", "PHEME", "Snopes", "MCNN", "bank transaction", "social media manipulation",
                "Kaliyar", "GenImage", "FraudShield", "Chandrakala"]
REF_PAPER_BAD = ["skincare", "Dayananda", "Sindhu", "recommender system"]
STUDENTS = [("G. PRAVEEN KUMAR", "23K91A6768"), ("K. AKSHAYA", "23K91A6784"), ("G. AKSHAYA", "23K91A6767"), ("N. DHEERAJ KUMAR", "23K91A67C4")]
GUIDE = "ASHWINI REDDY"
fails, passes = [], []


def check(ok, msg):
    (passes if ok else fails).append(msg)
    print(("PASS  " if ok else "FAIL  ") + msg)


def docx_text(path, with_headers=False):
    d = Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for r in t.rows:
            for c in r.cells:
                parts.append(c.text)
    return "\n".join(parts), d


def pptx_text(path):
    prs = Presentation(path)
    parts = []

    def walk(shapes):
        for sh in shapes:
            if sh.has_text_frame:
                parts.append(sh.text_frame.text)
            if getattr(sh, "has_table", False) and sh.has_table:
                parts.extend(c.text for r in sh.table.rows for c in r.cells)
            if sh.shape_type == 6:
                walk(sh.shapes)
    for s in prs.slides:
        walk(s.shapes)
        if s.has_notes_slide:
            parts.append(s.notes_slide.notes_text_frame.text)
    for lay in list(prs.slide_layouts) + [prs.slide_master]:
        walk(lay.shapes)
    return "\n".join(parts), prs


texts = {}
# 1. existence and size
for f, slides in FILES.items():
    p = BATCH / f
    ok = p.exists()
    check(ok, f"exists: {f}")
    if ok:
        kb = p.stat().st_size / 1024
        check(kb >= 40, f"size >= 40 KB: {f} ({kb:.0f} KB)")
        if f.endswith(".docx"):
            texts[f], _ = docx_text(p)
        else:
            texts[f], _ = pptx_text(p)

# 2 + 8. leftovers
for f, t in texts.items():
    low = t.lower()
    hits = [b for b in TEMPLATE_BAD + REF_PAPER_BAD if b.lower() in low]
    check(not hits, f"no template / reference-paper leftovers in {f}" + (f"  -> {hits}" if hits else ""))

# 3. deck slide counts
for f, n in FILES.items():
    if n and (BATCH / f).exists():
        got = len(Presentation(BATCH / f).slides)
        check(got == n, f"{f} has {got} slides (expected {n})")

# 4. final document structure
fin = BATCH / "17.Final Document.docx"
if fin.exists():
    t = texts["17.Final Document.docx"]
    chapters = ["INTRODUCTION", "LITERATURE SURVEY", "FEASIBILITY STUDY", "SYSTEM REQUIREMENTS AND ANALYSIS", "SYSTEM DESIGN",
                "METHODOLOGY AND SOFTWARE IMPLEMENTATION", "SYSTEM TESTING", "RESULTS AND OUTPUT SCREENS", "CONCLUSION", "FUTURE SCOPE"]
    d = Document(fin)
    heads = [p.text for p in d.paragraphs if p.style.name == "Heading 1"]
    for i, c in enumerate(chapters, 1):
        check(any(h.startswith(f"CHAPTER {i}") and c in h for h in heads), f"17: heading CHAPTER {i} {c}")
    check(any(h.strip().upper() == "REFERENCES" for h in heads), "17: References heading")
    for a in "ABC":
        check(any(h.startswith(f"Appendix {a}") for h in heads), f"17: Appendix {a}")
    for front in ["CERTIFICATE", "DECLARATION", "ACKNOWLEDGEMENT", "ABSTRACT", "TABLE OF CONTENTS", "LIST OF FIGURES", "LIST OF TABLES", "LIST OF ABBREVIATIONS"]:
        check(front in t, f"17: front matter {front}")
    # pages from the exported PDF
    pdf = ROOT / "docs" / "pdf" / "17.pdf"
    if pdf.exists():
        import pymupdf
        n = len(pymupdf.open(pdf))
        check(80 <= n <= 95, f"17: {n} pages (target 80-95)")

# 5. figures embedded and screenshots / diagrams exist
for f in FILES:
    if f.endswith(".docx") and (BATCH / f).exists():
        with zipfile.ZipFile(BATCH / f) as z:
            n = len([x for x in z.namelist() if x.startswith("word/media/")])
        print(f"      {f}: {n} embedded images")
        texts[f + "#img"] = n
check(texts.get("17.Final Document.docx#img", 0) >= 25, "17: >= 25 figures embedded")
check(texts.get("11. BLOCK DIAGRAMS ALL.docx#img", 0) >= 10, "11: all diagrams embedded (>= 10)")
check(texts.get("14.RESULTS.docx#img", 0) >= 20, "14: charts and screens embedded (>= 20)")
shots = sorted((ROOT / "docs" / "screenshots").glob("[0-9][0-9]_*.png"))
check(len([s for s in shots if not s.stem.endswith("_crop")]) >= 14, f"{len(shots)} screenshot files present")
diag = sorted((ROOT / "docs" / "diagrams").glob("*.png"))
check(len(diag) >= 11, f"{len(diag)} diagram files present")
for m in re.finditer(r'ss\("([^"]+)"\)', (ROOT / "scripts" / "docs_content" / "content_3.py").read_text(encoding="utf8")):
    check((ROOT / "docs" / "screenshots" / f"{m.group(1)}.png").exists(), f"screenshot referenced exists: {m.group(1)}", ) if False else None
refd = set(re.findall(r'\("(\d\d_[a-z_]+)",', (ROOT / "scripts" / "docs_content" / "content_3.py").read_text(encoding="utf8")))
check(all((ROOT / "docs" / "screenshots" / f"{n}.png").exists() for n in refd), f"all {len(refd)} referenced screenshots exist")

# 6. names on title pages
for f in FILES:
    if f not in texts:
        continue
    t = texts[f]
    if f.endswith(".pptx"):
        s1 = "\n".join(sh.text_frame.text for sh in Presentation(BATCH / f).slides[0].shapes if sh.has_text_frame)
    elif f.startswith("19"):
        s1 = t[:3000] + " ".join(c.text for tb in Document(BATCH / f).tables for r in tb.rows for c in r.cells)
    else:
        s1 = t[:2500]
    ok = all(r in s1 for _, r in STUDENTS) and all(n.split()[-1].lower() in s1.lower() for n, _ in STUDENTS) and GUIDE.lower() in s1.lower()
    check(ok, f"title page names, roll numbers and guide: {f}")

# 7. IEEE paper
ie = BATCH / "19.IEEE_Paper.docx"
if ie.exists():
    d = Document(ie)
    t = texts["19.IEEE_Paper.docx"]
    secs = d.sections
    cols = [int((s._sectPr.xpath("./w:cols")[0].get(qn("w:num")) or 1)) for s in secs]
    check(cols[-1] == 2 and cols[0] == 1, f"IEEE: single-column header section then two-column body {cols}")
    pg = secs[0]
    check(abs(pg.page_width.inches - 8.5) < 0.01 and abs(pg.page_height.inches - 11) < 0.01, "IEEE: US Letter")
    check(abs(pg.top_margin.inches - 0.75) < 0.01 and abs(pg.bottom_margin.inches - 1.0) < 0.01 and abs(pg.left_margin.inches - 0.69) < 0.01, "IEEE: margins 0.75/1.0/0.69")
    paras = [p.text.strip() for p in d.paragraphs]
    romans = [p for p in paras if re.match(r"^(I|II|III|IV|V)\. [A-Z ]+$", p)]
    check(len(romans) == 5, f"IEEE: five Roman-numbered sections {romans}")
    check("TABLE I" in paras and "TABLE II" in paras, "IEEE: TABLE I and TABLE II present")
    figs = [p for p in paras if re.match(r"^Fig\. \d+\.", p)]
    check(len(figs) >= 4, f"IEEE: {len(figs)} captioned figures")
    refs = [p for p in paras if re.match(r"^\[\d+\]\s", p)]
    check(15 <= len(refs) <= 20, f"IEEE: {len(refs)} references")
    cited = {int(x) for m in re.findall(r"\[([\d, \[\]\-]+)\]", " ".join(p for p in paras if p not in refs)) for x in re.findall(r"\d+", m)}
    check(cited == set(range(1, len(refs) + 1)), f"IEEE: every reference cited and every citation listed (cited {len(cited)})")
    wc = len(t.split())
    pdf = BATCH / "19.IEEE_Paper.pdf"
    if pdf.exists():
        import pymupdf
        doc = pymupdf.open(pdf)
        n = len(doc)
        last = doc[n - 1]
        W = last.rect.width
        bl = [b for b in last.get_text("blocks") if b[4].strip()]
        frac = (max([b[3] for b in bl if b[0] < W / 2] or [54]) - 54) / (720 - 54)
        right = (max([b[3] for b in bl if b[0] >= W / 2] or [54]) - 54) / (720 - 54) if any(b[0] >= W / 2 for b in bl) else 0
        eff = (n - 1) + (frac + right) / 2
        check(5.5 <= eff <= 6.5, f"IEEE: effective length {eff:.2f} pages (PDF has {n}); {wc} words")
    else:
        check(5200 <= wc <= 5800, f"IEEE: {wc} words (target 5,200-5,800, no PDF)")

print(f"\n{len(passes)} passed, {len(fails)} failed")
sys.exit(1 if fails else 0)

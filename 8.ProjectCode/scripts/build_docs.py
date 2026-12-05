"""Build documents 9, 10, 11, 12, 14, 15 and 17 at the batch root. Usage: python build_docs.py [--no-word]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from docbuild import Doc, finalize_with_word, set_font  # noqa: E402
from docs_content.common import *  # noqa: E402,F403
from docs_content import content_1 as c1, content_2 as c2, content_3 as c3  # noqa: E402

NO_WORD = "--no-word" in sys.argv
OUTDIR = BATCH
PDFDIR = ROOT / "docs" / "pdf"
PDFDIR.mkdir(parents=True, exist_ok=True)

ABSTRACT = ("Outpatient (OP) departments handle most hospital visits, yet patients still queue for hours to register, daily slots run out, and urgent cases wait "
            "behind mild ones. The base paper by Valenzuela-Núñez et al. (IEEE Access, 2024) combines machine-learning attendance prediction with an integer linear "
            "programme to schedule appointments with controlled overbooking, but it addresses one clinic and has no notion of clinical urgency, hospital choice or live queue "
            "information. This project, MediQueue, extends that idea into a district-wide OP booking system for 60 Hyderabad hospitals. A patient selects or types symptoms; "
            "severity (mild, moderate, severe, critical) is the maximum of a symptom-weight score, the baseline acuity of the condition predicted by a logistic-regression "
            "classifier, and red-flag rules. Hospitals are ranked by severity, distance, department and free slots. A seven-variable integer programme, driven by calibrated "
            "gradient-boosted no-show probabilities, allocates each booking to a day within the OP limit, a 15% overbooking cap and an emergency quota. A live queue pushes "
            "positions and no-show-aware waiting times over WebSockets, and referrals share a summary only after patient consent. In a seeded simulation of 1,200 patients "
            "all were booked with zero limit, attendance or quota violations; utilisation rose from 79.4% to 91.1%; the load coefficient of variation fell from 1.07 to 0.14; "
            "waiting-time error fell from 24.8 to 9.4 minutes. The condition classifier reached 91.2% top-1 and 99.3% top-3 accuracy on three-symptom queries, but exact "
            "agreement of severity with the project's reference table is only 55.2%, and no clinical validation was performed.")

ABBREV = [("API", "Application Programming Interface"), ("AUC", "Area Under the (ROC) Curve"), ("CBC", "COIN-OR Branch and Cut (solver)"), ("CV", "Coefficient of Variation"),
          ("DFD", "Data Flow Diagram"), ("ECE", "Expected Calibration Error"), ("ER", "Entity-Relationship"), ("ILP", "Integer Linear Programming"),
          ("JWT", "JSON Web Token"), ("MAE", "Mean Absolute Error"), ("ML", "Machine Learning"), ("OP", "Outpatient"), ("OSM", "OpenStreetMap"),
          ("REST", "Representational State Transfer"), ("ROC", "Receiver Operating Characteristic"), ("SPA", "Single-Page Application"),
          ("SVM", "Support Vector Machine"), ("UML", "Unified Modeling Language"), ("WS", "WebSocket")]


def student_lines(d, size=12):
    for n, r in STUDENTS:
        d.para(f"{n}      {r}", "center", size, space_after=2, spacing=1.15)


def title_page(d, doc_title=None, final=False):
    d.title_block([("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (DATA SCIENCE)", 13, True, 4), (f"{BATCH_NAME}", 12, False, 18)])
    d.title_block([(TITLE.upper(), 16 if final else 15, True, 14)])
    if final:
        d.title_block([("A project report submitted in partial fulfilment of the requirements for the award of the degree of", 12, False, 4),
                       ("BACHELOR OF TECHNOLOGY", 13, True, 2), ("in", 12, False, 2), ("COMPUTER SCIENCE AND ENGINEERING (DATA SCIENCE)", 13, True, 14)])
    if doc_title:
        d.title_block([(doc_title, 15, True, 18)])
    d.title_block([("Submitted by", 12, True, 6)])
    student_lines(d)
    d.title_block([("", 6, False, 6), ("Under the esteemed guidance of", 12, True, 4), (GUIDE, 12, False, 2), (GUIDE_DESIG, 12, False, 14),
                   (COLLEGE, 13, True, 2), (ADDRESS, 11, False, 2), (YEAR, 11, False, 2)])


def standalone(filename, doc_title, blocks):
    d = Doc(chapter_numbers=False)
    title_page(d, doc_title)
    d.pagebreak()
    d.render(blocks)
    out = OUTDIR / filename
    d.save(out)
    pages = None
    if not NO_WORD:
        pages = finalize_with_word(out, PDFDIR / (Path(filename).stem + ".pdf"), update_fields=False)
    print(f"{filename}: pages={pages}, figures={d.fig}, tables={d.tab}")


# ------------------------------------------------------------------ the six chapter documents
def doc9():
    b = [("h1", "Methodology")] + c2.METHOD + [("h1", "Novelty Against the Base Paper")] + c2.NOVELTY + [("h1", "Key Contributions"), ("n", c1.CONTRIBUTIONS)]
    standalone("9.METHODOLOGY&NOVELTY&KEY CONTRIBUTIONS.docx", "METHODOLOGY, NOVELTY AND KEY CONTRIBUTIONS", b)


def doc10():
    standalone("10.SCOPE & LIMITATIONS.docx", "SCOPE AND LIMITATIONS", c3.SCOPE_DOC)


def doc11():
    b = [("h1", "Block Diagrams"),
         ("p", "This document collects every diagram of MediQueue. Each diagram was generated from the actual data model and routes of the code (scripts/make_diagrams.py) and is followed by a paragraph that explains it."),
         ] + c2.diagram_blocks(True)
    standalone("11. BLOCK DIAGRAMS ALL.docx", "BLOCK DIAGRAMS", b)


def doc12():
    b = [("h1", "System Design")] + c2.DESIGN5 + [("h1", "Implementation")] + c2.IMPL6
    standalone("12.DESIGN &IMPLEMENTATION.docx", "DESIGN AND IMPLEMENTATION", b)


def doc14():
    standalone("14.RESULTS.docx", "RESULTS", [("h1", "Results and Output Screens")] + c3.RESULTS)


def refs_blocks(d):
    for i, r in enumerate(REFS, 1):
        p = d.d.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.45); p.paragraph_format.first_line_indent = Inches(-0.45); p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
        d._runs(p, f"[{i}]  " + r, 11)
    d.para(REF_NOTE, size=10.5, italic=True, spacing=1.15)


from docx.shared import Inches, Pt  # noqa: E402


def doc15():
    d = Doc(chapter_numbers=False)
    title_page(d, "CONCLUSION, FUTURE SCOPE AND REFERENCES")
    d.pagebreak()
    d.render([("h1", "Conclusion")] + c3.CONCLUSION + [("h1", "Future Scope")] + c3.FUTURE)
    d.h1_plain("References", center=False)
    refs_blocks(d)
    out = OUTDIR / "15.CONCLUSION&FUTURE SCOPE&REFERENCES.docx"
    d.save(out)
    pages = None if NO_WORD else finalize_with_word(out, PDFDIR / "15.pdf", update_fields=False)
    print(f"15: pages={pages}, figures={d.fig}, tables={d.tab}")


# ------------------------------------------------------------------ final report
APPX_C = ["01_landing", "02_login", "06_book_confirm", "08_my_tokens", "09_referrals_patient", "11_console_limits", "12_refer_modal"]


def code_file(rel, start=None, end=None):
    lines = (ROOT / rel).read_text(encoding="utf8").splitlines()
    lines = lines[(start or 1) - 1:end]
    return "\n".join(lines)


def doc17():
    d = Doc(chapter_numbers=True)
    s = d.d.sections[0]
    s.different_first_page_header_footer = True
    d.footer_page_numbers(s, 'lowerRoman')
    title_page(d, None, final=True)
    # certificate
    d.pagebreak()
    d.title_block([(COLLEGE, 13, True, 2), (DEPT, 12, True, 10), ("CERTIFICATE", 14, True, 12)])
    names = ", ".join(f"{n.title()} ({r})" for n, r in STUDENTS)
    d.para(f'This is to certify that the project report entitled "{TITLE}" is a bonafide record of the work carried out by {names}, in partial fulfilment of the requirements for the award of the degree of Bachelor of Technology in Computer Science and Engineering (Data Science) during the academic year {YEAR}, under my supervision.')
    for _ in range(3):
        d.para("", space_after=10)
    t = d.d.add_table(rows=2, cols=2)
    sig = [['Project Guide', GUIDE.title(), GUIDE_DESIG], ['Head of the Department', '[HOD NAME]'], ['Principal', '[PRINCIPAL NAME]'], ['External Examiner', '____________________']]
    for cell, lines in zip(t._cells, sig):
        cell.text = ''
        for i, line in enumerate(lines):
            pp = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
            pp.paragraph_format.line_spacing = 1.15; pp.paragraph_format.space_before = Pt(18 if i == 0 else 0)
            set_font(pp.add_run(line), 12, bold=(i == 0))
    # declaration
    d.pagebreak()
    d.title_block([("DECLARATION", 14, True, 12)])
    d.para(f'We hereby declare that the project report entitled "{TITLE}", submitted to the Department of Computer Science and Engineering (Data Science), {COLLEGE}, in partial fulfilment of the requirements for the award of the degree of Bachelor of Technology in Computer Science and Engineering (Data Science), is a record of original work carried out by us under the guidance of {GUIDE.title()}, {GUIDE_DESIG}. The results embodied in this report have not been submitted to any other university or institution for the award of any degree or diploma.')
    for _ in range(2):
        d.para("", space_after=8)
    for n, r in STUDENTS:
        d.para(f"{n.title()}      {r}", "right", 12, spacing=1.3, space_after=2)
    # acknowledgement
    d.pagebreak()
    d.title_block([("ACKNOWLEDGEMENT", 14, True, 12)])
    d.para(f"We express our sincere gratitude to our project guide, {GUIDE.title()}, {GUIDE_DESIG}, for valuable guidance, encouragement and constructive suggestions throughout this project.")
    d.para(f"We thank [HOD NAME], Head of the Department of Computer Science and Engineering (Data Science), for providing the facilities and support needed to complete this work, and [PRINCIPAL NAME], Principal, {COLLEGE}, for the encouragement given to us.")
    d.para("We thank the project coordinators and all faculty and staff members of the department for their help, and our families and friends for their constant support.")
    d.para("We also acknowledge the authors of the base paper, the creators of the public datasets used in this work (Disease Symptom Prediction, Doctor's Specialty Recommendation and Medical Appointment No Shows) and the OpenStreetMap contributors.")
    # abstract
    d.pagebreak()
    d.title_block([("ABSTRACT", 14, True, 12)])
    d.para(ABSTRACT)
    d.para("**Keywords:** appointment scheduling, overbooking, no-show prediction, severity triage, integer programming, live queue, hospital recommendation.", size=11)
    # TOC and lists
    d.pagebreak()
    d.toc("TABLE OF CONTENTS", 'TOC \\o "1-2" \\h \\z \\u')
    d.pagebreak()
    d.toc("LIST OF FIGURES", 'TOC \\h \\z \\c "Figure"')
    d.pagebreak()
    d.toc("LIST OF TABLES", 'TOC \\h \\z \\c "Table"')
    d.pagebreak()
    d.title_block([("LIST OF ABBREVIATIONS", 14, True, 8)])
    d.table("Abbreviations used in this report", ["Abbreviation", "Expansion"], [list(a) for a in ABBREV], [1.5, 4.8])
    # body section with arabic numbering
    d.new_section("decimal", 1)

    def chapter(title, blocks, filter_fn=None):
        bl = [b for b in blocks if not (filter_fn and filter_fn(b))]
        d.h1(title, newpage=d.h1n > 0)
        d.render(bl)
    chapter("Introduction", c1.CH1)
    chapter("Literature Survey", c1.CH2)
    chapter("Feasibility Study", c1.CH3)
    chapter("System Requirements and Analysis", c1.CH4)
    chapter("System Design", c2.DESIGN5)
    chapter("Methodology and Software Implementation", c2.METHOD + c2.IMPL6)
    chapter("System Testing", c3.CH7)
    chapter("Results and Output Screens", c3.RESULTS, lambda b: b[0] == "f" and Path(b[1]).stem in APPX_C)
    chapter("Conclusion", c3.CONCLUSION)
    chapter("Future Scope", c3.FUTURE)
    d.h1_plain("References")
    refs_blocks(d)
    # appendix A
    d.number_h2 = False
    d.h1_plain("Appendix A: Important Code")
    d.para("The listings below are the unmodified source of the core services (paths relative to 8.ProjectCode).", size=11)
    for rel in ["backend/app/services/triage.py", "backend/app/services/scheduling.py", "backend/app/services/recommend.py", "backend/app/services/queue.py",
                "backend/app/routes/bookings.py", "ml/train_triage.py", "ml/train_noshow.py"]:
        d.h2(rel, number=False)
        d.code(code_file(rel), 8)
    d.h1_plain("Appendix B: Installation and User Guide")
    d.render(c3.APP_B)
    d.h1_plain("Appendix C: Additional Screens")
    d.para("Screens not shown in Chapter 8, captured from the running application with real data.", size=11)
    d.render([b for b in c3.screen_blocks() if Path(b[1]).stem in APPX_C])
    out = OUTDIR / "17.Final Document.docx"
    d.save(out)
    pages = None if NO_WORD else finalize_with_word(out, PDFDIR / "17.pdf", update_fields=True)
    print(f"17: pages={pages}, figures={d.fig}, tables={d.tab}")


if __name__ == "__main__":
    which = [a for a in sys.argv[1:] if not a.startswith("--")] or ["9", "10", "11", "12", "14", "15", "17"]
    for w in which:
        {"9": doc9, "10": doc10, "11": doc11, "12": doc12, "14": doc14, "15": doc15, "17": doc17}[w]()

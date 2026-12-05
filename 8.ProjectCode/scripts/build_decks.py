"""Build the three decks from the templates, keeping each deck's slides and visual design.
7.Review_1_PPT.pptx (16) / 13.Review_2_PPT.pptx (20) / 16.Final_PPT.pptx (28)."""
import copy
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.util import Emu, Pt

sys.path.insert(0, str(Path(__file__).parent))
from docs_content.common import BATCH, TITLE, dg, ch, ss  # noqa: E402

TPL = Path(r"D:\abstracts\Templates")
PX = 9525


def crop(n, h=900):
    """First 1440 x h pixels of a tall full-page screenshot (keeps slide content readable)."""
    src = Path(ss(n)); dst = src.with_name(src.stem + "_crop.png")
    im = Image.open(src); im.crop((0, 0, im.width, min(h, im.height))).save(dst)
    return str(dst)

STU_R1 = "\n".join(f"{n}   {r}" for n, r in [("G. PRAVEEN KUMAR", "23K91A6768"), ("K. AKSHAYA", "23K91A6784"), ("G. AKSHAYA", "23K91A6767"), ("N. DHEERAJ KUMAR", "23K91A67C4")])
STU_FINAL = "\n".join(f"{r}   {n}" for n, r in [("G. Praveen Kumar", "23K91A6768"), ("K. Akshaya", "23K91A6784"), ("G. Akshaya", "23K91A6767"), ("N. Dheeraj Kumar", "23K91A67C4")])
GUIDE_LINE = "Mrs J. Ashwini Reddy, [DESIGNATION]"
DEPT_LINES = "Department of Computer Science and Engineering (Data Science)\n[COLLEGE NAME]\n[ACADEMIC YEAR, e.g. 2026-2027]"


def set_text(shape_or_tf, text, size=None):
    tf = shape_or_tf.text_frame if hasattr(shape_or_tf, "text_frame") else shape_or_tf
    lines = text.split("\n")
    p0 = tf.paragraphs[0]
    for p in tf.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    proto = copy.deepcopy(p0._p)

    def fill(p, line):
        runs = p.runs
        if runs:
            runs[0].text = line
            for r in runs[1:]:
                r._r.getparent().remove(r._r)
            r0 = runs[0]
        else:
            r0 = p.add_run(); r0.text = line
        if size:
            r0.font.size = Pt(size)
    fill(p0, lines[0])
    for line in lines[1:]:
        newp = copy.deepcopy(proto)
        tf._txBody.append(newp)
        from pptx.text.text import _Paragraph
        fill(_Paragraph(newp, tf), line)


def text_shapes(slide):
    out = []
    for sh in slide.shapes:
        if sh.shape_type == 13 or getattr(sh, "has_table", False) and sh.has_table:
            continue
        if sh.has_text_frame and sh.text_frame.text.strip():
            if sh.top >= 670 * PX:      # footer / page number
                continue
            out.append(sh)
    return out


def fill_table(slide, rows, header=None):
    tbl = next(sh for sh in slide.shapes if getattr(sh, "has_table", False) and sh.has_table).table
    data = ([header] if header else [[c.text for c in tbl.rows[0].cells]]) + rows
    trs = tbl._tbl.tr_lst
    while len(trs) > len(data):
        tbl._tbl.remove(trs[-1]); trs = tbl._tbl.tr_lst
    while len(trs) < len(data):
        tbl._tbl.append(copy.deepcopy(trs[-1])); trs = tbl._tbl.tr_lst
    for r, row in enumerate(data):
        for c, val in enumerate(row):
            set_text(tbl.cell(r, c).text_frame, str(val))


def big_pics(slide):
    return [sh for sh in slide.shapes if sh.shape_type == 13 and sh.width > 100 * PX and sh.top > 100 * PX]


def put_picture(slide, old, path, box=None):
    l, t, w, h = box if box else (old.left, old.top, old.width, old.height)
    old._element.getparent().remove(old._element)
    iw, ih = Image.open(path).size
    sc = min(w / iw, h / ih)
    nw, nh = int(iw * sc), int(ih * sc)
    slide.shapes.add_picture(str(path), l + (w - nw) // 2, t + (h - nh) // 2, nw, nh)


def fix_layout_footer(prs, new):
    for lay in list(prs.slide_layouts) + [prs.slide_master]:
        for sh in lay.shapes:
            if sh.has_text_frame and "Hidden Risk" in sh.text_frame.text:
                set_text(sh, new)


def apply(prs, spec, footer_replace=None):
    for idx, s in spec.items():
        slide = prs.slides[idx - 1]
        ts = text_shapes(slide)
        for k, val in enumerate(s.get("t", [])):
            if val is not None:
                set_text(ts[k], val, s.get("size", {}).get(k))
        if "table" in s:
            fill_table(slide, s["table"], s.get("header"))
        for k, (path, ) in enumerate(s.get("charts", [])):
            ch_shape = next(sh for sh in slide.shapes if getattr(sh, "has_chart", False) and sh.has_chart)
            rid = ch_shape._element.xpath(".//c:chart/@r:id")[0]
            put_picture(slide, ch_shape, path)
            slide.part.drop_rel(rid)
        for k, top in s.get("move", {}).items():
            ts[k].top = int(top * PX)
        pics = big_pics(slide)
        for k, p in enumerate(s.get("pics", [])):
            if p is None:
                continue
            path, box = (p if isinstance(p, tuple) else (p, None))
            put_picture(slide, pics[k], path, box)
    if footer_replace:
        for slide in prs.slides:
            for sh in slide.shapes:
                if sh.has_text_frame and sh.top >= 670 * PX and "Batch" in sh.text_frame.text:
                    set_text(sh, footer_replace)


def rewrite_notes(prs, label):
    """Replace any template speaker notes with project-specific talking points built from the slide itself."""
    for i, slide in enumerate(prs.slides, 1):
        if not slide.has_notes_slide:
            continue
        lines = [" ".join(sh.text_frame.text.split()) for sh in slide.shapes
                 if sh.has_text_frame and sh.text_frame.text.strip() and not sh.text_frame.text.strip().isdigit()]
        head = lines[0] if lines else label
        body = " ".join(lines[1:4])[:400]
        slide.notes_slide.notes_text_frame.text = (f"{label}, slide {i}: {head}. " + (f"Key points on the slide: {body}. " if body else "")
                                                   + "All numbers come from experiments/**/metrics.json and docs/REPORT_FACTS.md; say plainly where a metric was not measured.")


def clean_metadata(prs, label):
    """Remove the template project's name from document properties, theme names, shape names and alt text."""
    import re
    cp = prs.core_properties
    cp.title = f"MediQueue - {label}"; cp.author = "Batch B15 (CSDS-B)"; cp.last_modified_by = "Batch B15 (CSDS-B)"
    cp.subject = "AI-Driven Distributed OP Booking System with Intelligent Disease Severity Analysis and Dynamic Queue Position System"
    cp.keywords = "OP booking, severity triage, overbooking, live queue"; cp.comments = ""; cp.category = ""
    for rel in prs.slide_master.part.rels.values():
        if rel.reltype.endswith("/theme"):
            tp = rel.target_part
            tp._blob = tp.blob.replace(b"Hidden Risk", b"MediQueue")
    bad = re.compile("|".join(["fakeddit", "pheme", "snopes", "mcnn", "genimage", "fraud", "bank", "hidden risk"]), re.I)
    for slide in prs.slides:
        for el in slide._element.iter("{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr"):
            if bad.search(el.get("name", "")):
                el.set("name", "Card")
            if bad.search(el.get("descr", "")):
                el.set("descr", "")


def scan_leftovers(prs, bad):
    hits = []
    for i, slide in enumerate(prs.slides, 1):
        for sh in slide.shapes:
            texts = []
            if sh.has_text_frame:
                texts.append(sh.text_frame.text)
            if getattr(sh, "has_table", False) and sh.has_table:
                texts += [c.text for r in sh.table.rows for c in r.cells]
            for t in texts:
                for b in bad:
                    if b.lower() in t.lower():
                        hits.append((i, b, t[:50]))
    return hits


BAD = ["fakeddit", "pheme", "snopes", "mcnn", "bank", "fraud", "social media", "manipulat", "glove", "resnet", "[student", "[roll", "tensorflow", "flask", "kaliyar", "sarwosri", "[number]", "genimage"]

# =========================================================================================== REVIEW 1
R1 = {
    1: {"t": ["MediQueue", TITLE, None, None, STU_R1, None, GUIDE_LINE, DEPT_LINES], "size": {0: 54, 1: 24}},
    3: {"t": ["Abstract: booking an OP visit the way urgency demands",
              "The problem", "Patients queue for hours to register, daily slots run out and critical cases wait behind mild ones. Booking portals serve one hospital at a time.",
              "Our idea", "Extend the base paper's ML-driven, overbooking-aware scheduling: grade severity from symptoms, recommend hospitals, allocate days within OP limits and quotas, and show a live queue.",
              "The deliverable", "MediQueue: a web application for patients, OP desks and district administrators across 60 Hyderabad hospitals, with consent-gated referrals."]},
    4: {"t": ["Base paper",
              "C. Valenzuela-Nunez, G. Latorre-Nunez and F. Troncoso-Espinosa, \"Smart Medical Appointment Scheduling: Optimization, Machine Learning, and Overbooking to Enhance Resource Utilization,\" IEEE Access, vol. 12, 2024. DOI 10.1109/ACCESS.2024.3349953 [1]",
              "Method", "ML estimates each patient's propensity to attend (SVM chosen from five classifiers); an integer linear programme assigns patients to 15-minute slots with controlled overbooking (k = 2, alpha = 0.5, 120% probability sum).",
              "Data and reported results", "About 10,000 appointments of three specialties at one Chilean hospital (private). Occupancy 56.29% vs 52.26% for the hospital's own schedule; average attendance about 48%.",
              "Limitations stated or implied", "One clinic and one consultation room; private data; urgency only as a 'priority' flag; no hospital choice, no live queue, no referrals."]},
    5: {"header": ["Work", "Approach", "Data", "Reported result"],
        "table": [["Valenzuela-Nunez et al., 2024 [1]", "ILP + SVM attendance, overbooking", "~10,000 appointments, 3 specialties", "Occupancy 56.29% vs 52.26%"],
                  ["Omega, 2023 [2]", "ML to reduce uncertainty in outpatient scheduling", "Outpatient clinics (survey: not detailed)", "Not recorded in survey"],
                  ["IRE Journals, 2026 [3]", "ML-based appointment scheduling", "Not recorded in survey", "Not recorded in survey"],
                  ["IJSR, 2025 [4]", "Simulation-based optimisation, oncology hospital", "Simulated operations", "Not recorded in survey"],
                  ["Digital Health, 2025 [5]", "Qualitative study of AI appointment management", "Interviews", "Acceptability themes"]]},
    6: {"charts": [(ch("c11_basepaper_occupancy"),)], "t": ["Evidence: attendance prediction raises utilisation", "Takeaway",
              "In the base paper, predicted attendance lets the ILP overbook safely: 56.29% occupancy against 52.26% for the hospital, and above 79% when attendance probabilities exceed 80% [1].",
              "Caveat", "Their data are private, from one hospital and three specialties, with about 48% attendance. MediQueue reports its own measurements and never compares the numbers directly."]},
    7: {"t": ["Existing system and current approaches", "Walk-in registration", "Paper token", "Wait in hall", "Called in token order", "Consultation", "Paper referral letter",
              "Online portals", "Individual hospitals offer online appointments; patients cannot compare hospitals by department, distance or free capacity.",
              "First-come, first-served", "A critical and a mild case wait alike; referrals travel as paper letters and phone calls, slow and unconsented."]},
    8: {"t": ["Limitations of existing methods", "Long queues", "Crowded registration halls and repeated visits because the day's slots run out.",
              "No priority", "Critical cases are not separated from routine visits.", "Blind choice", "Patients do not know which hospital has the right department and capacity.",
              "Slow referrals", "Record sharing between hospitals relies on paper and calls, without patient consent control."]},
    9: {"t": ["Research gap", "Scope", "Scheduling research optimises one hospital's slots and no-shows [1]-[5].",
              "Severity", "Urgency is not derived from symptoms.", "Hospital choice", "No district-level recommendation by severity, location and department.",
              "Live information", "Patients get no dynamic position or waiting-time estimate.", "Referrals", "No consent-gated inter-hospital referral in the surveyed work."]},
    10: {"t": ["Problem statement",
               "Design a distributed, AI-driven OP booking system that grades the severity of a patient's symptoms, recommends suitable hospitals, allocates bookings within daily OP limits and emergency quotas, shows dynamic queue positions and waiting times, and supports secure inter-hospital referrals.",
               "Input", "Symptoms, location, visit date", "Output", "Severity, 3 hospitals, token, live wait", "Extra", "Consent-gated referral"]},
    11: {"t": ["Objectives",
               "Enable online OP booking across hospitals in a district.\nManage daily OP limits and emergency quotas automatically.\nClassify disease severity from symptoms using AI.\nRecommend suitable hospitals by severity, location and specialty.\nProvide dynamic queue positions and waiting-time estimates.\nSupport secure inter-hospital referrals and record sharing."]},
    12: {"t": ["Proposed approach", "Severity triage", "Symptom score + condition classifier + red-flag rules; severity is the maximum of the three.",
               "Recommendation", "Top 3 hospitals by distance, department, free slots and emergency capability.",
               "Day allocation", "Integer programme with calibrated no-show probabilities, 15% overbooking cap, emergency quota.",
               "Live queue", "Position and wait pushed over WebSockets; no-show-aware estimate.",
               "Web application", "FastAPI + React; patient, OP desk and administrator workspaces; consent-gated referrals; district dashboard."]},
    13: {"t": ["High-level proposed architecture", "Three tiers: React app, FastAPI services (triage, no-show, scheduling, recommendation, queue), SQLite and trained models"],
         "pics": [(dg("01_system_architecture"), (322 * PX, 124 * PX, 635 * PX, 475 * PX))]},
    14: {"t": ["Expected outcomes and contributions", "Severity-aware booking", "Urgent cases get priority and the emergency quota.",
               "Balanced load", "Recommendation spreads patients so no hospital exceeds its limit.", "Honest evaluation", "Seeded simulation of all six objectives; weak points reported.",
               "Better wait estimates", "No-show-aware waiting time instead of position x consult time.", "Safe overbooking", "Higher utilisation with controlled overflow.",
               "Consented referrals", "Summary shared only after patient consent."]},
    15: {"t": ["References",
               "[1] C. Valenzuela-Nunez, G. Latorre-Nunez, F. Troncoso-Espinosa, \"Smart medical appointment scheduling: Optimization, machine learning, and overbooking to enhance resource utilization,\" IEEE Access, vol. 12, 2024.\n[2] \"Using machine learning techniques to reduce uncertainty for outpatient appointment scheduling practices in outpatient clinics,\" Omega, 2023.\n[3] \"Smart healthcare appointment scheduling using machine learning,\" Iconic Research and Engineering Journals, 2026.\n[4] \"Simulation-based optimization of outpatient appointment scheduling in a Vietnam's oncology hospital,\" IJSR, 2025.\n[5] \"AI machine learning-driven outpatient appointment management: A qualitative study on acceptability,\" Digital Health, 2025."], "size": {1: 16}},
}

# =========================================================================================== REVIEW 2
R2 = {
    1: {"t": ["MediQueue", TITLE, None, None, STU_R1, None, GUIDE_LINE, DEPT_LINES], "size": {0: 54, 1: 24}},
    3: {"t": ["Recap: problem and proposed system", "Problem", "Long OP queues, daily slots that run out, no priority for critical cases and slow referrals between hospitals.",
              "Proposed system", "District-wide booking: severity triage, hospital recommendation, no-show-aware day allocation, live queue and consent-gated referral.",
              "Symptoms (131) or free text", "Severity triage", "Top-3 hospitals", "Day allocation (ILP)", "Token + live queue"]},
    4: {"t": ["System architecture",
              "Client: React 19 + Vite, Tailwind, Leaflet maps; light and dark themes.\n\nAPI: FastAPI on port 8215 with REST and one WebSocket per hospital.\n\nServices: triage, no-show, scheduling (PuLP/CBC), recommendation, queue hub.\n\nData: SQLite (hospitals, users, bookings, referrals) and two joblib models.\n\nExternal: Gemini (optional), OpenStreetMap, Cloudflare tunnel."],
         "pics": [(dg("01_system_architecture"), (60 * PX, 124 * PX, 700 * PX, 500 * PX))], "size": {1: 15}},
    5: {"t": ["Methodology: end-to-end workflow", "Public datasets", "Clean and split 80/20", "Train triage model", "Train no-show model", "Calibrate (isotonic)", "Evaluate (seed 7)", "Models + metrics.json",
              "Separate stages", "Triage, no-show, allocation, recommendation and queue are each evaluated alone, so every claim has its own measurement.",
              "Shared code", "The evaluation harness calls the same service functions as the API: no separate re-implementation.",
              "Reproducible", "Fixed seeds (42 for training, 7 for evaluation); all data public; metrics written to JSON."]},
    6: {"charts": [(ch("c12_dataset_splits"),)], "header": ["Dataset", "Size", "Use"],
        "table": [["Disease Symptom Prediction", "41 conditions, 304 unique symptom combinations", "Condition classifier, severity weights"],
                  ["Doctor's Specialty Recommendation", "Condition-to-specialist table", "14 departments"],
                  ["Medical Appointment No Shows", "110,522 appointments, 20.19% no-show", "Calibrated no-show model"],
                  ["OpenStreetMap hospitals", "973 raw, 60 selected", "District network (seeded limits and quotas)"],
                  ["Sample patients", "736 synthetic, flagged is_sample", "Realistic queues and dashboard"]]},
    7: {"t": ["Data preprocessing", "Symptoms", "Normalised names; multi-hot vectors over 133 symptoms; training combinations augmented with random subsets (243 -> 5,103 rows) because patients report few symptoms.",
              "No-show data", "Age clipped 0-100, gender flag, lead days, weekday, binary flags; negative lead times removed; stratified 80/20 split (88,417 / 22,105).",
              "Hospital data", "Named general and multi-specialty hospitals kept; departments derived from OSM tags; OP limits 40-250 and quotas 8-15% seeded (seed 2024)."]},
    8: {"move": {1: 600}, "t": ["Severity and allocation logic", "Sizes taken from the training scripts."],
        "header": ["Component", "Size / setting"],
        "table": [["Condition classifier", "Logistic regression, 133 inputs, 41 classes"], ["No-show model", "HistGradientBoosting 200 iterations, depth 6 + isotonic"],
                  ["Day allocation", "7 binary variables, CBC solver"], ["Hospital score", "4 weights per severity level"]],
        "pics": [(dg("11_flowchart_severity"), (75 * PX, 124 * PX, 693 * PX, 518 * PX))]},
    9: {"t": ["Training configuration", "No-show model: ROC and reliability on the hold-out set"],
        "header": ["Setting", "Value"],
        "table": [["Condition model", "Logistic regression, C = 2.0, max_iter 2000"], ["Augmentation", "Random subsets, >= 2 symptoms, seed 42"], ["No-show model", "HistGB: 200 iterations, lr 0.08, depth 6"],
                  ["Calibration", "Isotonic, 3-fold"], ["Split (no-show)", "Stratified 80/20, seed 42"], ["Overbooking cap", "15% above OP limit"], ["Hardware", "i5-1135G7, 7.8 GB, no GPU"]],
        "pics": [(ch("c09_noshow_roc_calibration"), (672 * PX, 230 * PX, 550 * PX, 330 * PX))]},
    10: {"t": ["Decision logic", "Severity", "Maximum of symptom-weight band, confident condition acuity (>= 50%) and red-flag rules.",
               "Allocation", "Critical + today: emergency quota. Otherwise an ILP picks the day minimising urgency-weighted delay + overbooking penalty.",
               "Queue", "Order: emergency, critical, severe, moderate/mild, then token; wait = sum of (1 - p_noshow) x consult minutes."],
         "pics": [(dg("10_flowchart_allocation"), (30 * PX, 150 * PX, 460 * PX, 480 * PX))]},
    11: {"t": ["Data flow and modules", "DFD level 1"], "header": ["Module", "Responsibility"],
         "table": [["Routes: auth, hospitals, bookings", "Validate, authorise, call services, notify hub"], ["Services: triage, no-show, scheduling, recommend, queue", "All logic; shared by API and evaluation"],
                   ["Console, referrals, dashboard", "Queue actions, consent-gated referral, district aggregates"]],
         "pics": [(dg("04_dfd_level1"), (200 * PX, 124 * PX, 880 * PX, 316 * PX))]},
    12: {"t": ["Database design and UML", "UML class diagram"], "header": ["Table", "Key fields", "Relations"],
         "table": [["hospitals", "op_limit, emergency_quota, specialties", "1 - N bookings"], ["users", "role, hospital_id", "staff -> hospital"],
                   ["bookings", "severity, token, noshow_prob, status", "FK hospital, patient"], ["referrals", "consent, status, summary", "FK booking, 2 hospitals"]],
         "pics": [(dg("06_uml_class_diagram"), (700 * PX, 124 * PX, 520 * PX, 480 * PX))]},
    13: {"t": ["Technology stack", "Language", "Python 3.11, JavaScript (JSX)", "Machine learning", "scikit-learn: logistic regression, gradient boosting, isotonic calibration",
               "Optimisation", "PuLP with the CBC solver", "Backend", "FastAPI, Uvicorn, SQLAlchemy, PyJWT, bcrypt, WebSockets",
               "Frontend", "React 19, Vite 7, Tailwind 4, Leaflet, framer-motion", "Data / maps / tunnel", "SQLite, OpenStreetMap, Gemini (optional), Cloudflare tunnel"]},
    14: {"t": ["Implementation progress", "60", "hospitals in the network", "15/15", "smoke-test checks passing", "6,434", "lines of code (backend, frontend, ML, scripts)"],
         "header": ["Component", "Status"],
         "table": [["Data, triage and no-show models", "Done"], ["Allocation with limits and quotas", "Done"], ["Recommendation and live queue (WebSocket)", "Done"],
                   ["Console, referrals, district dashboard", "Done"], ["Seeded evaluation of all six objectives", "Done"], ["Output screens with real data", "Done"],
                   ["Unit-test suite", "Not started"], ["User acceptance test", "Not done"]]},
    15: {"charts": [(ch("c13_prelim_summary"),)], "t": ["Preliminary results", "91.2%", "condition top-1, 3 symptoms (top-3: 99.3%)", "91.1%", "utilisation with overbooking (fixed booking: 79.4%)", "9.4 min", "wait-estimate MAE (naive: 24.8 min)"]},
    16: {"t": ["Output screens", "Hospital recommendation: three ranked hospitals on the map", "Hospital console: live queue"],
         "pics": [(ss("05_book_hospitals"), (91 * PX, 124 * PX, 507 * PX, 484 * PX)), (ss("10_console_queue"), (679 * PX, 124 * PX, 512 * PX, 484 * PX))]},
    17: {"t": ["Initial testing and observations",
               "The severity grader is conservative: 203 of 303 mild-reference cases were graded moderate, and 54 of 279 severe cases were graded moderate (5.9% under-triage).\n\nThe no-show model has AUC 0.73 but is well calibrated (ECE 0.003).\n\nOnly a smoke test exists; no unit tests, load tests or user study yet."],
         "header": ["Test", "Scope", "Result"],
         "table": [["End-to-end smoke test", "API + WebSocket flow", "15 / 15 passed"], ["Severity evaluation", "912 cases", "55.2% agreement; 5.9% under-triage"], ["Network simulation", "1,200 bookings", "0 limit violations"],
                   ["Queue simulation", "150 x 60 patients", "MAE 9.4 min"], ["Overbooking simulation", "300 days", "79.4% -> 91.1%"]]},
    18: {"t": ["Challenges and corrective actions", "Small symptom dataset", "Augmented subsets, top-3 reporting, honest limits stated.", "Weak no-show signal", "Isotonic calibration so probabilities are usable.",
               "Over-triage of mild cases", "Kept as the safe direction; thresholds to be clinically reviewed.", "Overbooking overflow", "15% hard cap plus expected-attendance constraint.",
               "Live consistency", "Notify-then-refetch WebSocket protocol.", "Synthetic data risk", "Sample patients flagged and labelled in the UI."]},
    19: {"t": ["Next steps", "Unit and API tests", "Pilot with an OP desk", "Clinical review", "Final report and demo",
               "Add a pytest suite for triage, allocation and queue; run a latency and load check; collect feedback from OP desk staff and patients; have a clinician review the severity thresholds; then finalise the report and presentation."]},
}

# =========================================================================================== FINAL
FOOT = "Dept. of CSE (DS)  |  Batch B15  |  Final Review"
W = (60 * PX, 175 * PX, 1160 * PX, 425 * PX)
FINAL = {
    1: {"t": [TITLE, None, "Team Details : Batch B15", STU_FINAL, "Under the Esteemed Guidance of\nMrs J. Ashwini Reddy\n[DESIGNATION]",
              "DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (DATA SCIENCE)  ·  [COLLEGE NAME]  ·  [ACADEMIC YEAR]"], "size": {0: 26}},
    2: {"t": ["Table of Contents", "Abstract\nBase Paper and Literature Survey\nResearch Gap and Problem Statement\nObjectives and Proposed System\nArchitecture, Methodology and Design\nImplementation\nResults, Performance and Comparison\nOutput Screens\nConclusion, Future Scope and References"]},
    3: {"t": ["Abstract", "Patients queue for hours to register for OP visits, daily slots run out and urgent cases wait behind mild ones. MediQueue is a district-wide OP booking system for 60 Hyderabad hospitals. Severity (mild to critical) is the maximum of a symptom score, a classifier-based condition acuity and red-flag rules; hospitals are ranked by severity, distance, department and free slots; an integer programme driven by calibrated no-show probabilities allocates each booking within OP limits, a 15% overbooking cap and an emergency quota; a live queue pushes no-show-aware waits; referrals share data only after consent. In simulation all 1,200 bookings were placed with zero violations, utilisation rose from 79.4% to 91.1% and wait-estimate error fell from 24.8 to 9.4 minutes."], "size": {1: 20}},
    4: {"t": ["Base Paper", "C. Valenzuela-Nunez, G. Latorre-Nunez, F. Troncoso-Espinosa, \"Smart Medical Appointment Scheduling: Optimization, Machine Learning, and Overbooking to Enhance Resource Utilization,\" IEEE Access, vol. 12, 2024.\n\n- ILP maximising expected utility with no-show risk and overbooking; SVM attendance prediction.\n- Data: ~10,000 appointments, 3 specialties, one Chilean hospital (private).\n- Result: occupancy 56.29% vs 52.26% for the hospital's schedule.\n- Gaps: one clinic, no severity, no hospital choice, no live queue, no referral."], "size": {1: 20}},
    5: {"header": ["Work", "Methodology", "Data", "Key results", "Limitations"],
        "table": [["Valenzuela-Nunez et al. 2024 [1]", "ILP + SVM, overbooking", "~10,000 appts, 3 specialties", "56.29% vs 52.26% occupancy", "One clinic; private data"],
                  ["Omega 2023 [2]", "ML for scheduling uncertainty", "Outpatient clinics", "Not recorded", "Single facility"],
                  ["IRE Journals 2026 [3]", "ML appointment scheduling", "Not recorded", "Not recorded", "Single facility"],
                  ["IJSR 2025 [4]", "Simulation-based optimisation", "Oncology hospital (simulated)", "Not recorded", "One hospital"],
                  ["Digital Health 2025 [5]", "Qualitative acceptability study", "Interviews", "Acceptability themes", "No system measured"]]},
    6: {"header": ["Work", "Research gap"],
        "table": [["Valenzuela-Nunez et al. [1]", "Single clinic; no urgency from symptoms, no hospital choice, no live queue."], ["Omega 2023 [2]", "Focus on uncertainty within one outpatient setting."],
                  ["IRE Journals 2026 [3]", "Facility-level scheduling; no district network."], ["IJSR 2025 [4]", "One oncology hospital; simulation only."],
                  ["Digital Health 2025 [5]", "Acceptability only; no booking system measured."]]},
    7: {"t": ["Problem Statement", "OP registration involves long queues and overcrowding; limited daily slots leave many patients without a same-day consultation; critical cases are not prioritised; coordination and referrals between hospitals are slow.\n\nNeed: an intelligent booking system that prioritises by severity, spreads load across hospitals and keeps patients informed in real time."], "size": {1: 22}},
    8: {"t": ["Objectives", "Enable online OP booking across hospitals in a district.\n2. Manage daily OP limits and emergency quotas automatically.\n3. Classify disease severity from symptoms using AI.\n4. Recommend suitable hospitals by severity, location and specialty.\n5. Provide dynamic queue positions and waiting-time estimates.\n6. Support secure inter-hospital referrals and record sharing."], "size": {1: 22}},
    9: {"t": ["Proposed System", "Symptoms: picked from 131 or typed (Gemini / keyword mapping).\nSeverity: maximum of symptom score, condition acuity and red flags.\nRecommendation: top 3 hospitals by severity, distance, department, free slots.\nAllocation: ILP with calibrated no-show probabilities, 15% cap, emergency quota.\nLive queue: position and no-show-aware wait over WebSockets.\nReferral: consent-gated, tracked to completion; district dashboard."], "size": {1: 20}},
    10: {"t": ["System Architecture", "Three tiers: React app, FastAPI services and SQLite + trained models"], "pics": [(dg("01_system_architecture"), (200 * PX, 175 * PX, 880 * PX, 425 * PX))]},
    11: {"t": ["Methodology", "End-to-end workflow: symptoms, severity, recommendation, allocation, queue, referral"], "pics": [(dg("02_high_level_workflow"), W)]},
    12: {"t": ["Dataset, Features and Models", "Data: Disease Symptom Prediction (41 conditions, 304 combinations, 243/61 split); Medical Appointment No Shows (110,522 rows, 88,417/22,105); 60 OSM hospitals; 736 synthetic sample patients.\n\nCondition model: logistic regression on 133 multi-hot symptoms, augmented to 5,103 rows.\n\nNo-show model: HistGradientBoosting + isotonic calibration; features age, gender, lead days, weekday, SMS and comorbidity flags.\n\nSeverity = max(score band, condition acuity, red flags)."], "size": {1: 18}},
    13: {"t": ["Decision Workflow", "Allocation: emergency quota, else seven-day integer programme"], "pics": [(dg("10_flowchart_allocation"), (300 * PX, 175 * PX, 680 * PX, 425 * PX))]},
    14: {"t": ["User-System Interaction", "Sequence of one booking through the API, services, database and WebSocket hub"], "pics": [(dg("07_sequence_diagram"), (150 * PX, 175 * PX, 980 * PX, 425 * PX))]},
    15: {"t": ["Database Design", "Entity-relationship diagram (4 SQLite tables)"], "pics": [(dg("09_er_diagram"), (250 * PX, 175 * PX, 780 * PX, 425 * PX))]},
    16: {"header": ["Module", "Implementation"],
         "table": [["Triage", "Symptom score + logistic regression + red-flag rules; reasons returned with every result"], ["Allocation", "PuLP/CBC, 7 binary variables, expected-attendance and 15% cap constraints"],
                   ["Recommendation", "Weighted score with severity-dependent weights; top 3 with explanations"], ["Live queue", "Priority order, no-show-aware wait, notify-then-refetch WebSockets"],
                   ["Referral and security", "Consent gate, role checks, JWT, bcrypt"], ["Testing", "15-check smoke test and seeded evaluation harness"]]},
    17: {"t": ["Results - Model Performance", "Measured with experiments/**/metrics.json (ml/eval.py, seed 7). Severity and queue figures use simulated demand; no clinical validation."],
         "header": ["Metric", "Result", "Evaluated on"],
         "table": [["Condition top-1 / top-3 accuracy", "91.15% / 99.34%", "305 held-out cases, 3 symptoms"], ["Condition macro-F1", "0.8206", "same"], ["Red-flag critical recall", "100%", "9 red-flag cases"],
                   ["Severity agreement / under-triage", "55.15% / 5.92%", "912 cases vs reference table"], ["No-show ROC-AUC", "0.7281", "22,105 hold-out appointments"], ["No-show ECE (calibrated)", "0.0029", "same"]]},
    18: {"t": ["Confusion Matrix and ROC Curve", "Severity vs reference acuity (n = 912)", "No-show ROC and reliability (AUC 0.728)"],
         "pics": [(ch("c08_severity_confusion"), (60 * PX, 175 * PX, 560 * PX, 415 * PX)), (ch("c09_noshow_roc_calibration"), (640 * PX, 175 * PX, 600 * PX, 415 * PX))]},
    19: {"t": ["Parameter Analysis: Overbooking Cap", "Utilisation rises with the cap (79.4% -> 96.7%)", "Overflow jumps beyond 15% (4% -> 20% -> 39%); 15% selected"],
         "pics": [(ch("c10_cap_utilisation"), (60 * PX, 175 * PX, 560 * PX, 340 * PX)), (ch("c10_cap_overflow"), (660 * PX, 175 * PX, 560 * PX, 340 * PX))]},
    20: {"header": ["Measurement", "Result"],
         "table": [["End-to-end smoke test", "15 / 15 checks passed"], ["Network simulation", "1,200 / 1,200 booked; 0 limit, attendance and quota violations"], ["Load spread (CV) / busiest hospital",
                   "0.14 vs 1.07 / 100% vs 587% of limit (nearest-hospital policy)"], ["Wait-estimate MAE", "24.8 -> 9.4 -> 6.7 min (naive -> no-show-aware -> live update)"],
                   ["Observed API latency", "Dashboard GET 112-233 ms (not a formal benchmark)"]]},
    21: {"t": ["Comparison with Base Paper (context only - different data and tasks)", "Numbers are not comparable: different data (private, 48% attendance vs public, ~80% attendance), different definitions of occupancy and utilisation, real schedule vs simulation."],
         "header": ["System", "Data", "No-show model", "Result", "Severity", "Queue, referral"],
         "table": [["Base paper [1]", "~10,000 private appts, 1 hospital", "SVM", "56.29% vs 52.26%", "Priority flag", "No"],
                   ["MediQueue", "110,522 public appts + simulation", "GB + isotonic, AUC 0.73", "79.4% -> 91.1% (sim.)", "Yes", "Live + consent"],
                   ["Added scope", "60-hospital district", "ECE 0.003", "Load CV 0.14", "Reasons", "Dashboard"]]},
    22: {"t": ["Output - Severity and Hospital Recommendation", "Severity: Severe, Bronchial Asthma 85%", "Top 3 hospitals on the map"],
         "pics": [(ss("04_book_severity"), (43 * PX, 175 * PX, 576 * PX, 360 * PX)), (ss("05_book_hospitals"), (657 * PX, 175 * PX, 576 * PX, 360 * PX))]},
    23: {"t": ["Output - Token and Live Queue", "Token 14: position 11, estimated wait 37 min", "Hospital console: queue by priority"],
         "pics": [(ss("07_token_live"), (43 * PX, 175 * PX, 576 * PX, 360 * PX)), (ss("10_console_queue"), (657 * PX, 175 * PX, 576 * PX, 360 * PX))]},
    24: {"t": ["Output - Referrals and District Dashboard", "Referrals: consent, accept, complete", "District dashboard: 60 hospitals, 740 bookings"],
         "pics": [(crop("13_referrals_desk"), (43 * PX, 175 * PX, 576 * PX, 360 * PX)), (crop("14_dashboard"), (657 * PX, 175 * PX, 576 * PX, 360 * PX))]},
    25: {"t": ["Conclusion", "MediQueue books OP visits district-wide: 1,200 of 1,200 simulated bookings placed with 0 limit, attendance or quota violations.\nUtilisation 79.4% -> 91.1% with calibrated overbooking; load CV 1.07 -> 0.14.\nSeverity: 91.2% top-1 / 99.3% top-3 and 100% red-flag recall, but only 55.2% agreement with the reference table and 5.9% under-triage.\nWait-estimate error 24.8 -> 9.4 -> 6.7 minutes.\nLimits: simulated demand, synthetic capacities, no clinical validation, no unit tests or user study."], "size": {1: 20}},
    26: {"t": ["Future Scope", "Clinical validation of severity rules; a larger local symptom dataset.\nRetrain the no-show model on local data; richer features.\nBatch re-optimisation of day allocation overnight.\nTime-of-day slots, SMS reminders, Telugu/Hindi interface.\nPostgreSQL, message broker, CI with unit and load tests, security hardening.\nPilot with real OP desks to measure waits and no-show rates."], "size": {1: 22}},
    27: {"t": ["References", "[1] C. Valenzuela-Nunez et al., IEEE Access, vol. 12, 2024, doi: 10.1109/ACCESS.2024.3349953.\n[2] Omega, 2023; [3] IRE Journals, 2026; [4] IJSR, 2025; [5] Digital Health, 2025 (titles in the report).\n[6] T. Cayirli, E. Veral, Prod. Oper. Manage., 12(4), 2003.\n[7] L. R. LaGanga, S. R. Lawrence, Decis. Sci., 38(2), 2007.\n[9] C. Zacharias, M. Pinedo, Prod. Oper. Manage., 23(5), 2014.\n[11] S. L. Harris, M. Samorani, Decis. Support Syst., 142, 2021.\n[17] F. Pedregosa et al., JMLR 12, 2011.   [18] B. Zadrozny, C. Elkan, KDD 2002.\n[21] S. Mitchell et al., PuLP, 2011.   Datasets: Kaggle (CC BY-SA / BY-NC-SA); OpenStreetMap (ODbL)."], "size": {1: 15}},
}


def build(tpl, spec, out, footer=None, nslides=None, layout_footer=None):
    prs = Presentation(TPL / tpl)
    assert len(prs.slides) == nslides, (tpl, len(prs.slides))
    apply(prs, spec, footer)
    if layout_footer:
        fix_layout_footer(prs, layout_footer)
    rewrite_notes(prs, out.stem.split(".", 1)[-1])
    clean_metadata(prs, out.stem.split(".", 1)[-1].replace("_", " "))
    prs.save(out)
    hits = scan_leftovers(prs, BAD)
    print(out.name, "slides", len(prs.slides), "leftovers", hits)


if __name__ == "__main__":
    build("Review_1_PPT.pptx", R1, BATCH / "7.Review_1_PPT.pptx", None, 16, "MediQueue  ·  Review 1")
    build("Review_2_PPT.pptx", R2, BATCH / "13.Review_2_PPT.pptx", None, 20, "MediQueue  ·  Review 2")
    build("Final_PPT.pptx", FINAL, BATCH / "16.Final_PPT.pptx", FOOT, 28)

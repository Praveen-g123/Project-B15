"""Build 19.IEEE_Paper.docx (US Letter, two columns, Times New Roman) from docs/REPORT_FACTS.md figures. Usage: python build_ieee.py [--no-word]"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

sys.path.insert(0, str(Path(__file__).parent))
from docbuild import finalize_with_word, set_font  # noqa: E402
from docs_content.common import BATCH, ROOT, STUDENTS, GUIDE, REFS, dg  # noqa: E402

IE = ROOT / "docs" / "ieee"
# reference order of first citation (indices into common.REFS)
ORDER = [0, 5, 6, 8, 7, 9, 10, 12, 1, 2, 3, 4, 18, 16, 17, 20, 21, 22, 23, 19]
IEEE_REFS = [REFS[i] for i in ORDER]
assert len(IEEE_REFS) == 20

ABSTRACT = ("Outpatient (OP) departments are crowded, daily slots run out and urgent patients wait behind mild ones, yet scheduling research mostly "
            "optimises the appointments of a single clinic. This paper presents MediQueue, a district-wide OP booking system for 60 Hyderabad hospitals that "
            "extends machine-learning-supported overbooking with severity triage, hospital recommendation, a live queue and consent-gated referrals. Severity is "
            "the maximum of a symptom-weight score, the acuity of the condition predicted by a logistic-regression classifier, and red-flag rules. A seven-variable "
            "integer programme driven by calibrated gradient-boosted no-show probabilities places each booking within the OP limit, a 15% overbooking cap and an "
            "emergency quota, and a WebSocket queue pushes no-show-aware waiting times. In a seeded simulation of 1,200 patients all were booked with no limit, "
            "attendance or quota violations; utilisation rose from 79.4% to 91.1%, the load coefficient of variation fell from 1.07 to 0.14 and waiting-time "
            "error fell from 24.8 to 9.4 minutes. Severity agreed with the project's reference table in only 55.2% of cases (5.9% under-triage), and no clinical validation was performed.")
INDEX = "appointment scheduling, hospital recommendation, integer programming, no-show prediction, overbooking, queue management, severity triage"

CONTRIB = ["a severity grader that takes the maximum of a symptom score, a classifier-based condition acuity and red-flag rules;",
           "a no-show-aware, severity-weighted integer programme that allocates booking days within OP limits, a 15% overbooking cap and an emergency quota;",
           "a live queue whose waiting-time estimate discounts expected no-shows and is pushed over WebSockets, plus a consent-gated referral workflow;",
           "a seeded, openly reported evaluation of six objectives, including the weak points of the prototype."]

INTRO = [
    "Outpatient (OP) departments handle the largest share of hospital visits. In many district hospitals the day starts with a registration queue: patients arrive early, wait for a paper token and are often told that the day's slots are over. Excessive waiting lowers patient satisfaction [8], and missed appointments waste scarce capacity. Online portals exist, but each serves one hospital, treats a critical and a mild case alike and offers no view of which hospital in the district has the right department and free capacity.",
    "Appointment scheduling has a long literature. Overbooking - accepting more bookings than slots because some patients will not attend - raises provider productivity [2], [3] and can be formulated with explicit no-show probabilities [4]. Machine learning supplies those probabilities [5], [6], and the choice and calibration of the classifier matters for the schedule [7]. The base paper [1] combines a support vector machine for attendance with an integer linear programme for 15-minute slots at one Chilean hospital. It does not consider clinical urgency beyond a priority flag, the choice among several hospitals, or live information for the patient.",
    "This paper presents MediQueue, a distributed OP booking system for a district (60 Hyderabad hospitals) that adds those missing parts. Its contributions are:",
]
INTRO_AFTER = "The rest of the paper is organised as follows. Section II surveys related work, Section III describes the methodology and implementation, Section IV reports the results and Section V concludes."
HARDWARE = "All training, simulation and measurement was run on one laptop: Intel Core i5-1135G7 at 2.40 GHz (4 cores, 8 threads), 7.8 GB of RAM, Windows 11, no GPU. The models are small enough that no accelerator was needed."
SOFTWARE = "The backend uses Python 3.11 with FastAPI, SQLAlchemy over SQLite, scikit-learn, pandas, NumPy, PuLP with the CBC solver, PyJWT and bcrypt. The frontend uses React 19, Vite 7, Tailwind CSS 4 and Leaflet with OpenStreetMap tiles. The Gemini API is optional for free-text symptom mapping; without a key a keyword matcher is used. Everything is free software."

LIT = [
    "**Base paper.** Valenzuela-Núñez et al. [1] propose an integer linear programme that maximises the expected utility of a medical centre under no-show risk and overbooking. Attendance propensity is estimated by machine learning from about 10,000 appointments of three specialties (Neurology, Gynecology, Otorhinolaryngology) of one hospital in Concepción, Chile; five classifiers were compared and a support vector machine was chosen for the best recall, F-measure and AUC. Patients are scheduled in order of type (priority, first-time, regular) into 15-minute slots, at most two patients share a slot, the attendance probabilities per slot may sum to at most 120%, and a parameter alpha = 0.5 gave the highest occupancy. The model reached an average occupancy of 56.29% against 52.26% for the hospital's own schedule, with average attendance of about 48%. The data are private, there is one consultation room, urgency is a fixed patient type, and there is no hospital choice or real-time component.",
    "**Overbooking.** Cayirli and Veral review outpatient scheduling and show that no rule is best everywhere [2]. LaGanga and Lawrence show that overbooking improves access and productivity when no-shows are common [3], and Zacharias and Pinedo model overbooking with explicit no-show probabilities [4]. These works motivate MediQueue's controlled overbooking cap and its penalty for exceeding the OP limit.",
    "**No-show prediction.** Hanauer and Huang build a no-show model from several data sources to support overbooking [5]; Samorani and LaGanga schedule appointments given individual, day-dependent no-show predictions [6]; Harris and Samorani show that the probabilistic classifier chosen affects the resulting schedule [7]. We therefore calibrate our gradient-boosted classifier, since expected attendance is a sum of probabilities.",
    "**Waiting and acceptability.** Sun et al. report that shorter waiting raised outpatient satisfaction in a Chinese tertiary hospital [8]. A 2025 qualitative study examines the acceptability of AI-driven appointment management [12], which motivates showing the reasons behind every automated decision.",
    "**Recent surveyed works.** Three further works apply machine learning or simulation to outpatient scheduling: an Omega 2023 paper on reducing uncertainty in outpatient clinics [9], a 2026 IRE Journals paper on machine-learning appointment scheduling [10] and a 2025 IJSR study of simulation-based optimisation in an oncology hospital [11]. Our survey recorded only their titles, venues and years, so no results are quoted. Triage in emergency departments is standardised by the Emergency Severity Index [13]; MediQueue is not a clinical triage tool and uses four coarse levels.",
    "**Positioning.** Relative to the base paper [1], MediQueue changes the unit of decision. The base paper optimises a weekly slot schedule of one clinic in one batch; MediQueue answers one booking request at a time but across many hospitals, ranks hospitals by urgency and capacity, discriminates patients by symptom-derived severity instead of a fixed type, and keeps the patient informed after booking. It also reports calibration of the no-show probabilities, which the schedule depends on [7].",
    "**Research gap.** The surveyed work optimises the slots and no-shows of one facility. Distributed booking across a district with severity-based prioritisation, hospital recommendation, a live queue and inter-hospital referral is still limited, and this is the gap addressed here.",
]
LIT_TABLE = [
    ["[1]", "ILP + SVM, overbooking", "~10,000 appts, 3 specialties, 1 hospital", "Occupancy 56.29% vs 52.26%", "One clinic; private data"],
    ["[9]", "ML, scheduling uncertainty", "Outpatient clinics", "Not recorded", "Single clinic"],
    ["[10]", "ML appointment scheduling", "Not recorded", "Not recorded", "Single facility"],
    ["[11]", "Simulation optimisation", "Oncology hospital (simulated)", "Not recorded", "One hospital"],
    ["[12]", "Qualitative acceptability", "Interviews", "Acceptability themes", "No system measured"],
    ["Ours", "Triage + ILP + live queue", "110,522 appts + 304 symptom sets; simulation", "Util. 79.4 -> 91.1%", "Simulated demand"],
]

METH = [
    ("p", "**A. Pipeline.** The patient's journey has six stages (Fig. 1 and Fig. 2): symptom capture, severity triage, hospital recommendation, day allocation, live queue and referral. The system is a React application over a FastAPI service with five services (triage, no-show, scheduling, recommendation, queue), a SQLite database of hospitals, users, bookings and referrals, and two joblib models."),
    ("f", dg("01_system_architecture"), "Fig. 1. Three-tier architecture of MediQueue.", 3.3),
    ("p", "**B. Data.** Three public datasets and one derived network are used. The Disease Symptom Prediction dataset [17] has 41 conditions and 304 unique symptom combinations over 133 symptoms, with symptom weights from 1 to 7; unique combinations are split 80/20 (243 train, 61 test) and the training rows are augmented with random symptom subsets to 5,103 rows because patients report few symptoms. A Doctor's Specialty Recommendation table [19] maps conditions to 14 departments. The Medical Appointment No Shows dataset [18] has 110,522 appointments with a 20.19% no-show rate, split 80/20 (88,417 train, 22,105 test); its features are age, gender, lead days, weekday and binary SMS, scholarship and comorbidity flags. Sixty Hyderabad hospitals were selected from 973 OpenStreetMap records [20]; OP limits (40-250), emergency quotas (8-15%) and consultation times (3-4.5 min) are seeded. Rows with a negative lead time are removed and age is clipped to 0-100. The 736 patients that fill today's queues in the demonstration are synthetic and flagged as such."),
    ("p", "**C. Severity.** For selected symptoms S with weights w_s, score = sum of w_s gives a level L1 (below 8 mild, 8-14 moderate, 15-23 severe, 24 or more critical). A multinomial logistic regression (C = 2.0) over a multi-hot vector gives the likely condition c; if its probability is at least 0.5, its baseline acuity gives L2. Red-flag rules (for example chest pain with breathlessness) give L3. The severity is max(L1, L2, L3). A weak signal can thus never hide an urgent case, and every result lists its reasons. A department comes from the condition-to-specialist table."),
    ("p", "**D. Red-flag rules.** Single symptoms force a level: coma, altered sensorium, weakness of one body side, slurred speech, stomach bleeding and acute liver failure give critical; blood in sputum, bloody stool and fluid overload give severe. Combinations also force a level: chest pain with breathlessness or with sweating and high fever with confusion give critical, and breathlessness with a fast heart rate or high fever with a stiff neck give severe. Because each signal can only raise the level, adding a rule makes the grader more cautious but never less. Critical results show emergency advice, restrict the suggestions to emergency-capable hospitals and enable the emergency quota."),
    ("p", "**E. Design choices.** A linear model was chosen for the condition classifier because only 243 training combinations exist and a deep model would over-fit; gradient boosting handles the non-linear effect of lead time and age in the 110,522-row appointment data; and a per-booking integer programme was chosen over a global batch schedule because it answers instantly and its seven variables make the constraints transparent. The price is that the allocation is greedy and not globally optimal, and the no-show model sees only four of its ten features at booking time. The solver time per booking is reported by the project documentation as a few milliseconds but was not benchmarked here."),
    ("p", "**F. Hospital recommendation.** Each hospital is scored as w_d exp(-D/8) + w_s m + w_a a + w_e e, where D is the haversine distance in km, m the specialty match (1, 0.5 or 0), a the free-slot fraction and e the emergency flag. The weights depend on severity, for example (0.35, 0.30, 0.35, 0) for mild and (0.55, 0.10, 0.05, 0.30) for critical cases. Moderate and severe cases are never sent to a hospital without the department, and critical cases only to emergency-capable hospitals; the top three are shown."),
    ("p", "**G. No-show model.** Histogram gradient boosting (200 iterations, depth 6, learning rate 0.08) from scikit-learn [14] is wrapped in three-fold isotonic calibration [15]. Calibration matters because expected attendance is the sum of probabilities. At booking time only age, gender, lead time and weekday are known; the other flags default to zero (SMS to one)."),
    ("p", "**H. Day allocation.** For a booking with no-show probability p at a hospital with OP limit C, let n_d be the bookings and E_d = sum (1 - p_i) the expected attendance on day d of the next seven days. Day d is feasible if E_d + (1 - p) <= C and n_d + 1 <= floor(1.15 C). With binary x_d, urgency weight w (critical 100, severe 20, moderate 6, mild 3) and delay i_d in days, the 0-1 programme"),
    ("eq", "min sum_d x_d [ w i_d + 5 max(0, n_d + 1 - C) ],  s.t. sum_d x_d = 1"),
    ("p", "is solved by CBC through PuLP [16]. Urgent patients therefore accept an overbooked slot today, while mild patients move to a day with room. A critical request for today first takes an emergency-quota slot if one is free; if no day is feasible the request is rejected with a reason."),
    ("f", dg("02_high_level_workflow"), "Fig. 2. Main flow: symptoms, severity, recommendation, allocation, token and live queue.", 3.3),
    ("p", "**I. Live queue.** Waiting patients are ordered by priority (emergency, critical, severe, moderate and mild) and token. The estimated wait of the patient at position k is m times the sum over the k - 1 patients ahead of (1 - p_j), where m is the hospital's consultation time blended with the mean of the last ten real consultations. Every change sends a queue_changed message over WebSockets and clients refetch."),
    ("p", "**J. Referral and security.** A referral moves through pending-consent, sent, accepted and completed; the receiving hospital sees neither the patient's name nor the clinical summary until the patient consents. Passwords are hashed with bcrypt, sessions use JWT, and routes enforce patient, staff and administrator roles."),
    ("p", "**K. Implementation.** The REST API groups endpoints into authentication, hospitals (with symptom vocabulary, free-text mapping, triage and recommendation), bookings, console, referrals and dashboard, plus one WebSocket channel per hospital and channel 0 for the district dashboard. Inputs are validated (age 0-120, visit date within 30 days, text length 2-1000), and errors return 422, 403, 404 or 409 with a message that the interface shows with a retry action. The database has four tables: hospitals (location, specialties, emergency capability, OP limit, emergency quota), users (role, hospital), bookings (token, severity, priority, symptoms, condition, no-show probability, status) and referrals (consent, status, JSON summary). Free text is accepted from Gemini only if it matches an exact vocabulary key, and a disclaimer states that every AI output is decision support, with call-108 advice for critical results."),
    ("p", "**L. Worked example.** The text 'fever, cough, breathlessness since two days' is mapped to high_fever, cough and breathlessness. The symptom score and the classifier (bronchial asthma 85%, pneumonia 12%, tuberculosis 2%) give severity severe and the pulmonology department; the three nearest hospitals with the department are Axon Hospital (0.66 km), Government Chest Hospital (1.67 km) and Nizam's Institute of Medical Sciences (1.77 km). Booking at Axon Hospital returns a token at position 11 with an estimated wait of about 36 minutes."),
    ("p", "**M. Evaluation protocol.** A seeded harness (seed 7) calls the real service functions. The network simulation books 1,200 patients over three days from random locations with OP limits scaled to 4% so that demand exceeds capacity, and audits every hospital-day. The queue simulation uses 150 queues of 60 real held-out appointments with gamma-distributed consultation times (mean 4 min); the overbooking simulation uses 300 days with a limit of 40. An end-to-end smoke test drives the live API and WebSocket."),
]

RES_P1 = ("All numbers come from the project's metric files, produced on the laptop of Section I-A. Table II summarises them. Demand, locations, capacities and consultation times are simulated; only no-show outcomes are real, and severity is compared with a project-defined reference table, not clinician judgement.")
TABLE2 = [
    ["Condition top-1 / top-3 (3 symptoms, n = 305)", "91.15% / 99.34%"],
    ["Condition macro-F1 (3 symptoms)", "0.8206"],
    ["Red-flag cases graded critical (9)", "100%"],
    ["Severity agreement with reference (n = 912)", "55.15%"],
    ["Under-triage (graded below reference)", "5.92%"],
    ["No-show ROC-AUC / ECE (n = 22,105)", "0.7281 / 0.0029"],
    ["Simulated requests booked (1,200)", "100%"],
    ["Limit / attendance / quota violations", "0 / 0 / 0"],
    ["Bookings moved to a later day", "16.1%"],
    ["Utilisation, fixed -> overbooking", "79.35% -> 91.14%"],
    ["Overflow days at 15% cap", "4.0%"],
    ["Department match of booked hospital", "97.75%"],
    ["Load CV, MediQueue vs nearest", "0.138 vs 1.073"],
    ["Busiest hospital load vs nearest", "100% vs 587%"],
    ["Mean distance vs nearest", "3.76 vs 2.52 km"],
    ["Wait MAE: naive / no-show-aware / live", "24.81 / 9.44 / 6.70 min"],
    ["Referrals reaching the department (200)", "100%"],
]
OBJ = [["1 Online booking", "1,200 of 1,200 booked in 60 hospitals", "Achieved"], ["2 Limits and quotas", "0 violations; utilisation 79.4 -> 91.1%", "Achieved"],
       ["3 Severity", "91.2% top-1; red-flag recall 100%; agreement 55.2%", "Partly"], ["4 Recommendation", "97.75% department match; load CV 0.14", "Achieved"],
       ["5 Queue and wait", "WebSocket updates; MAE 24.8 -> 6.7 min", "Achieved"], ["6 Referrals", "Consent gate verified; 200 of 200 matched", "Achieved"]]
SEV_CM = [["mild", "30", "203", "70", "0"], ["moderate", "0", "243", "57", "0"], ["severe", "0", "54", "200", "25"], ["critical", "0", "0", "0", "30"]]
CAP = [["0 (fixed)", "79.35", "0.0", "0.0"], ["5", "83.27", "0.0", "2.0"], ["10", "87.24", "0.67", "4.0"], ["15 (used)", "91.14", "4.0", "6.0"], ["20", "94.51", "20.33", "7.98"], ["30", "96.68", "39.0", "9.7"]]
RES = [
    ("p", "**A. Severity.** The condition classifier is correct first in 91.2% and within the top three in 99.3% of three-symptom queries; on full symptom lists it scored 100% on only 61 cases, which is an upper bound. All red-flag cases were graded critical. Exact agreement with the reference table is only 55.15%: the grader over-triages (203 of 303 mild-reference cases were graded moderate and 70 severe) and 54 of 279 severe-reference cases were graded moderate, giving 5.92% under-triage. It is conservative but unvalidated, and would overload hospitals if used unchanged at scale. Table III gives the full confusion matrix; the share of cases graded at or above the reference was 100% for mild, 100% for moderate, 80.65% for severe and 100% for critical."),
    ("t3", "Severity against reference acuity (n = 912)", ["Reference", "mild", "mod.", "severe", "crit."], SEV_CM, [0.8, 0.5, 0.5, 0.55, 0.5]),
    ("p", "**B. No-show model.** An AUC of 0.73 shows that no-shows are only moderately predictable from these features, but the model is well calibrated (ECE 0.003), which is what overbooking requires. The calibration step itself changed the Brier score by only 0.0001."),
    ("p", "**C. Allocation and overbooking.** All 1,200 simulated requests were booked and the audit found no violation of the OP limit, expected attendance or emergency quota; with demand of 400 per day against 368 slots, 16.1% of bookings rolled over to a later day. Overbooking raised mean utilisation from 79.35% to 91.14% at a cost of 6.0 extra bookings per day. Fig. 3(a) sweeps the cap: overflow stays below 1% up to 10%, is 4.0% at 15% and reaches 20.3% and 39.0% at 20% and 30%, so 15% was chosen (Table IV). The 15% row reproduces the stored overbooking result exactly."),
    ("t3", "Effect of the overbooking cap (300 days, limit 40)", ["Cap (%)", "Utilisation (%)", "Overflow days (%)", "Extra bookings/day"], CAP, [0.8, 0.85, 0.95, 0.85]),
    ("f", str(IE / "fig3_results.png"), "Fig. 3. (a) Utilisation (bars) and overflow days (line) against the overbooking cap; (b) waiting-time error; (c) load of the busiest hospital.", 3.4),
    ("p", "**D. Recommendation and queue.** The booked hospital had the required department in 97.75% of cases. Spreading load cut the coefficient of variation from 1.073 to 0.138: with a nearest-hospital policy the busiest hospital received 587% of its limit against 100% for MediQueue, at the price of 1.24 km more travel on average. The no-show-aware wait estimate reduced the mean absolute error from 24.81 to 9.44 minutes, and to 6.70 minutes after a mid-queue live update (Fig. 3(b), (c))."),
    ("p", "**E. System behaviour.** The 15-check smoke test passed: free text was mapped to breathlessness, cough and high fever; the severity was severe (likely bronchial asthma, pulmonology); three hospitals were suggested; booking gave position 11 with about 36 minutes; Call next moved the patient to position 10 and 32 minutes through a WebSocket push; an inserted emergency moved the patient back to position 11; a full day rolled over to the next; and a referral stayed hidden from the receiver until consent. Figs. 4 and 5 show the hospital-recommendation and console screens with real data."),
    ("f", str(IE / "fig4_hospitals.png"), "Fig. 4. Output screen: three ranked hospitals for a severe pulmonology case.", 3.3),
    ("f", str(IE / "fig5_console.png"), "Fig. 5. Output screen: hospital console with the priority-ordered queue.", 3.3),
    ("p", "**F. Comparison with the base paper.** The base paper reports 56.29% occupancy against 52.26% for the hospital's schedule on private data with about 48% attendance [1]. Our 91.14% utilisation was measured in a simulation on a public dataset with about 80% attendance and a different definition of utilisation (attended patients divided by the limit), so the numbers are not comparable and we draw no conclusion from them. What the two studies share is the finding that predicted attendance makes overbooking safe; what MediQueue adds is severity, hospital choice, a live queue and referrals."),
    ("p", "**G. Test conditions.** The network simulation books 1,200 patients with 400 requests per day against a district capacity of 368 slots per day (OP limits scaled to 4%), of whom 111 were mild, 551 moderate, 459 severe and 79 critical; 17 bookings used the emergency quota. The queue simulation draws 150 queues of 60 held-out appointments with real no-show outcomes; the wait error is measured at every position of every queue. The overbooking simulation reuses the same held-out appointments and seed for every cap. All runs use one fixed seed, so the numbers are reproducible but come from a single run without confidence intervals."),
    ("p", "**H. Error analysis.** Under-triage arises when three low-weight symptoms give a low score and the classifier is below 50% confidence, so neither the score nor the condition acuity lifts the level; the 54 severe cases graded moderate are of this kind. Over-triage arises in the opposite way: a confident classifier lifts a mild-reference case to the acuity of the predicted condition, or a score of 8 or more moves it to moderate. Both effects are visible in Table III. Referral behaved as designed in simulation: in 200 referrals the receiving hospital always had the requested department, at a mean distance of 2.49 km, and role checks in the smoke test blocked a patient from the dashboard and a desk user from other hospitals' consoles."),
    ("p", "**I. Threats to validity.** The results are simulation results on public data. Demand, locations, capacities and consultation times are synthetic, so absolute waits and utilisation would differ in a real district. The severity evaluation uses all 304 unique symptom combinations, including combinations that were in the classifier's training split, and the reference acuity table is project-defined rather than clinical. The no-show data come from another country and a different health system. Each result is a single seeded run without confidence intervals. These limits mean that the figures demonstrate that the method works as designed, not that it would perform identically in practice."),
    ("t3", "Objectives versus outcomes", ["Objective", "Outcome", "Status"], OBJ, [0.95, 1.9, 0.6]),
    ("p", "**J. Reproducibility.** Every number in this section can be regenerated: the two model trainers use seed 42, the harness ml/eval.py uses seed 7 and writes experiments/eval/metrics.json, the cap sweep is scripts/sensitivity.py, and the smoke test is scripts/smoke_test.py against the running API. The datasets are public and committed with their licences, and sample patients are flagged so that synthetic data cannot be mistaken for real records."),
    ("p", "**K. Observed limits.** Failure cases are the under-triaged severe cases above, conditions with overlapping symptoms (macro-F1 0.82), and longer travel. Dashboard requests answered in 112 and 233 ms in the observed log, but no formal load test, unit-test suite, security audit or user study was done, and the Gemini mapper was not exercised."),
]
CONC = [
    "MediQueue shows that severity triage, no-show-aware allocation, hospital recommendation, a live queue and consent-gated referrals can be built as one district-level system on a laptop with free software. Against the six objectives, five were achieved at prototype level in simulation: all 1,200 requests were booked with no limit or quota violations, utilisation rose from 79.4% to 91.1%, load spread fell from a coefficient of variation of 1.07 to 0.14, and the waiting-time error fell from 24.8 to 9.4 minutes. The severity objective was only partly met: red-flag recall was 100% but agreement with the reference table was 55.2% with 5.9% under-triage, and no clinician reviewed the rules.",
    "The main finding is that calibrated no-show probabilities allow overbooking to be controlled by an explicit cap, with a clear trade-off between utilisation and overflow. The limitations are a small symptom dataset (304 combinations), simulated demand and synthetic capacities, a no-show dataset from another country, greedy online allocation, and the absence of unit, load, security and user testing.",
    "For hospital administrators the practical message is that the overbooking cap and the urgency weights are explicit, editable parameters whose effect can be read from Table IV, and that the console lets the desk override the system by inserting emergencies and marking no-shows. For patients the main benefit is transparency: the severity grade, the reasons for it, the choice of hospital and the position in the queue are all visible and update without reloading the page.",
    "Future work includes clinical validation of the severity rules against labelled triage data, retraining on local appointment data, overnight batch re-optimisation of allocations, time-of-day slots with SMS reminders, a Telugu and Hindi interface, a production database and message broker, and a pilot with real OP desks.",
]


# ------------------------------------------------------------------ docx helpers
def run(p, text, size, bold=False, italic=False):
    r = p.add_run(text); set_font(r, size, bold, italic); return r


def rich(p, text, size, **kw):
    for tok in re.split(r"(\*\*[^*]+\*\*)", text):
        if not tok:
            continue
        if tok.startswith("**"):
            run(p, tok[2:-2], size, True, True)
        else:
            run(p, tok, size, kw.get("bold", False), kw.get("italic", False))


def fmt(p, align="j", first=0.2, after=2, before=0, line=1.0, keep=False):
    pf = p.paragraph_format
    pf.alignment = {"j": WD_ALIGN_PARAGRAPH.JUSTIFY, "c": WD_ALIGN_PARAGRAPH.CENTER, "l": WD_ALIGN_PARAGRAPH.LEFT}[align]
    pf.first_line_indent = Inches(first) if first else None
    pf.space_after = Pt(after); pf.space_before = Pt(before); pf.line_spacing = line
    if keep:
        pf.keep_with_next = True


def set_cols(section, n, space=360):
    cols = section._sectPr.xpath("./w:cols")
    if cols:
        c = cols[0]
    else:
        c = OxmlElement("w:cols"); section._sectPr.append(c)
    c.set(qn("w:num"), str(n)); c.set(qn("w:space"), str(space))


def no_borders(table):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        x = OxmlElement(f"w:{e}"); x.set(qn("w:val"), "nil"); b.append(x)
    tblPr.append(b)


def build():
    d = Document()
    st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(10); st._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    s = d.sections[0]
    s.page_width, s.page_height = Inches(8.5), Inches(11)
    s.top_margin, s.bottom_margin, s.left_margin, s.right_margin = Inches(0.75), Inches(1.0), Inches(0.69), Inches(0.69)
    # title (24 pt, centred)
    p = d.add_paragraph(); fmt(p, "c", 0, 4, 0); run(p, "MediQueue: AI-Driven Distributed OP Booking with Severity Analysis and a Dynamic Queue", 24)
    # authors table
    people = [(n.title().replace("K. ", "K. "), r) for n, r in STUDENTS]
    t = d.add_table(rows=1, cols=5); t.alignment = WD_TABLE_ALIGNMENT.CENTER; no_borders(t)
    cells = t.rows[0].cells
    for c, (n, r) in zip(cells[:4], people):
        c.text = ""
        for i, line in enumerate([n, f"Roll No. {r}", "Dept. of CSE (Data Science)", "[COLLEGE NAME], [CITY]", "[email address]"]):
            pp = c.paragraphs[0] if i == 0 else c.add_paragraph()
            fmt(pp, "c", 0, 0); run(pp, line, 9, bold=(i == 0), italic=(i >= 3))
    cells[4].text = ""
    for i, line in enumerate([GUIDE.title().replace("J. Ashwini", "J. Ashwini"), "Project Guide, [DESIGNATION]", "Dept. of CSE (Data Science)", "[COLLEGE NAME], [CITY]", "[email address]"]):
        pp = cells[4].paragraphs[0] if i == 0 else cells[4].add_paragraph()
        fmt(pp, "c", 0, 0); run(pp, line, 9, bold=(i == 0), italic=(i >= 3))
    sp = d.add_paragraph(); fmt(sp, "c", 0, 4); run(sp, "", 4)
    # two-column body
    sec = d.add_section(WD_SECTION.CONTINUOUS)
    set_cols(sec, 2)
    p = d.add_paragraph(); fmt(p, "j", 0, 3); run(p, "Abstract—", 9, True, True); run(p, ABSTRACT, 9, True)
    p = d.add_paragraph(); fmt(p, "j", 0, 6); run(p, "Index Terms—", 9, True, True); run(p, INDEX, 9, True)

    def sec_head(txt):
        p = d.add_paragraph(); fmt(p, "c", 0, 3, 6, keep=True); run(p, txt, 10, True)

    def sub_head(txt):
        p = d.add_paragraph(); fmt(p, "l", 0, 2, 3, keep=True); run(p, txt, 10, italic=True)

    def para(txt):
        p = d.add_paragraph(); fmt(p, "j", 0.2, 2); rich(p, txt, 10)

    def fig(path, cap, w=3.3):
        p = d.add_paragraph(); fmt(p, "c", 0, 1, 3, keep=True); p.add_run().add_picture(str(path), width=Inches(w))
        c = d.add_paragraph(); fmt(c, "c", 0, 5); run(c, cap, 8)

    def table(num, title, headers, rows, widths):
        p = d.add_paragraph(); fmt(p, "c", 0, 0, 4, keep=True); run(p, f"TABLE {num}", 8)
        p = d.add_paragraph(); fmt(p, "c", 0, 2, 0, keep=True); run(p, title.upper(), 8)
        tb = d.add_table(rows=1, cols=len(headers)); tb.style = "Table Grid"; tb.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(headers):
            c = tb.rows[0].cells[i]; c.text = ""; fmt(c.paragraphs[0], "c", 0, 0); run(c.paragraphs[0], h, 7.5, True)
        for row in rows:
            cs = tb.add_row().cells
            for i, v in enumerate(row):
                cs[i].text = ""; fmt(cs[i].paragraphs[0], "l", 0, 0); run(cs[i].paragraphs[0], v, 7.5)
        for r in tb.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Inches(w)
        sp = d.add_paragraph(); fmt(sp, "c", 0, 3); run(sp, "", 3)

    # I
    sec_head("I. INTRODUCTION")
    for t_ in INTRO:
        para(t_)
    for i, c in enumerate(CONTRIB, 1):
        p = d.add_paragraph(); fmt(p, "j", 0, 1); p.paragraph_format.left_indent = Inches(0.25); p.paragraph_format.first_line_indent = Inches(-0.2)
        run(p, f"{i}) {c}", 10)
    para(INTRO_AFTER)
    sub_head("A. System Hardware"); para(HARDWARE)
    sub_head("B. Software Requirements"); para(SOFTWARE)
    # II
    sec_head("II. LITERATURE SURVEY")
    for t_ in LIT[:3]:
        para(t_)
    table("I", "Comparison of surveyed works", ["Work", "Approach", "Data", "Reported result", "Limitation"], LIT_TABLE, [0.35, 0.75, 0.9, 0.8, 0.65])
    for t_ in LIT[3:]:
        para(t_)
    # III
    sec_head("III. METHODOLOGY")
    for b in METH:
        if b[0] == "p":
            para(b[1])
        elif b[0] == "eq":
            p = d.add_paragraph(); fmt(p, "c", 0, 3); run(p, b[1], 9, italic=True)
        else:
            fig(b[1], b[2], b[3])
    # IV
    sec_head("IV. RESULTS")
    para(RES_P1)
    table("II", "Measured results (seeded evaluation, seed 7)", ["Measure", "Result"], TABLE2, [2.35, 1.1])
    for b in RES:
        if b[0] == "p":
            para(b[1])
        elif b[0] == "t3":
            table({"Severity against reference acuity (n = 912)": "III", "Effect of the overbooking cap (300 days, limit 40)": "IV", "Objectives versus outcomes": "V"}[b[1]], b[1], b[2], b[3], b[4])
        else:
            fig(b[1], b[2], b[3])
    # V
    sec_head("V. CONCLUSION")
    for t_ in CONC:
        para(t_)
    sec_head("REFERENCES")
    for i, r in enumerate(IEEE_REFS, 1):
        p = d.add_paragraph(); fmt(p, "j", 0, 1)
        p.paragraph_format.left_indent = Inches(0.25); p.paragraph_format.first_line_indent = Inches(-0.25)
        rich(p, f"[{i}]  " + r.replace("*", ""), 8)
    return d


if __name__ == "__main__":
    d = build()
    out = BATCH / "19.IEEE_Paper.docx"
    d.save(out)
    words = sum(len(p.text.split()) for p in d.paragraphs) + sum(len(c.text.split()) for t in d.tables for r in t.rows for c in r.cells)
    print("words (incl. tables):", words)
    if "--no-word" not in sys.argv:
        pages = finalize_with_word(out, BATCH / "19.IEEE_Paper.pdf", update_fields=False)
        print("pages:", pages)

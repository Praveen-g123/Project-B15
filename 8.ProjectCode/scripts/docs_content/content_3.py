"""Chapters 7-10, results, scope document and appendix text."""
from .common import dg, ch, ss

SMOKE = [
    ["1", "District network loaded", "60 hospitals returned", "Pass"],
    ["2", "Free text 'fever, cough, breathlessness' mapped (keyword matcher)", "breathlessness, cough, high_fever", "Pass"],
    ["3", "Severity of the three symptoms", "severe; likely Bronchial Asthma, Pulmonology", "Pass"],
    ["4", "Red-flag rule: chest pain + breathlessness", "critical with emergency advice", "Pass"],
    ["5", "Hospital suggestions", "Axon Hospital 0.66 km; Government Chest Hospital 1.67 km; Nizam's Institute of Medical Sciences 1.77 km", "Pass"],
    ["6", "Booking", "Token 12 at Axon Hospital, position 11, about 36 min (OP booking 12 of 240)", "Pass"],
    ["7", "Call next pushes a live update over WebSocket", "position 11 -> 10, wait 36 -> 32 min", "Pass"],
    ["8", "Emergency inserted at the desk", "patient position 10 -> 11", "Pass"],
    ["9", "Console shows the emergency first", "emergency at top of queue", "Pass"],
    ["10", "OP limit 2 at Adithya Hospital, four bookings", "placed on 2026-11-01, 2026-11-01, 2026-11-02, 2026-11-02", "Pass"],
    ["11", "Referral to Government Chest Hospital (Pulmonology)", "waits for consent; summary hidden from receiver", "Pass"],
    ["12", "Consent -> accept -> complete", "accepted with new token 10, then completed", "Pass"],
    ["13", "Patient sees the referral booking in My tokens", "listed", "Pass"],
    ["14", "Role checks", "patient blocked from dashboard; desk blocked from other hospitals' consoles", "Pass"],
    ["15", "District dashboard", "739 bookings, average wait 14.9 min, severity mix returned", "Pass"],
]

CH7 = [
    ("h2", "Testing Strategy"),
    ("p", "Testing combined three layers: (i) a seeded evaluation harness (ml/eval.py) that calls the real triage, recommendation, allocation and queue code on simulated demand and measures each objective; (ii) an end-to-end smoke test (scripts/smoke_test.py) that drives the running API and WebSocket through the complete patient, desk, referral and administrator flow; and (iii) manual inspection of every screen while capturing the output screens with real data. The project has no pytest unit-test suite; this is stated as a limit in Section 7.9."),
    ("h2", "Unit Testing"),
    ("p", "No stand-alone unit tests were written. The individual service functions - triage.classify, recommend, allocate, day_stats and the wait formula - are exercised directly (without HTTP) by the evaluation harness, which audits their outputs: for example, after 1,200 simulated bookings the harness checks every hospital-day against the OP limit, the expected-attendance limit and the emergency quota, and found 0 violations of each. These are functional audits, not isolated unit tests."),
    ("h2", "Integration Testing"),
    ("p", "The smoke test is the integration test. It runs against the live API (http://127.0.0.1:8215) and the WebSocket and was run on 31 October 2026 on the development laptop with the seeded database; all 15 checks passed."),
    ("t", "Smoke-test checks and results", ["#", "Check", "Observed", "Result"], SMOKE, [0.3, 2.3, 3.0, 0.6]),
    ("h2", "Functional Testing"),
    ("p", "Each functional requirement of Chapter 4 maps to evidence. FR2-FR3 (symptom mapping and severity) are covered by checks 2-4 and by the 912-case severity evaluation; FR4 by check 5 and the network simulation; FR5-FR6 by checks 6, 8 and 10 and the stress test; FR7 by checks 6-8; FR8 by checks 7-9; FR9 by checks 11-13; FR10 by check 15. FR1 (registration and login) was exercised through the demo logins used in every run but not by a dedicated registration test."),
    ("h2", "Security Testing"),
    ("p", "Security checks were limited to role-based access (check 14: a patient cannot open the dashboard, and a desk user cannot open another hospital's console) and consent gating (check 11: the referral summary is hidden from the receiving hospital before consent). Password hashing (bcrypt) and token expiry are implemented by design but were not independently tested, and no penetration test, rate-limit test or dependency audit was done. The development JWT secret is a placeholder that must be replaced through the environment in any real deployment."),
    ("h2", "Validation and Edge Cases"),
    ("t", "Edge cases", ["Case", "Expected behaviour", "Evidence"], [
        ["Day already at the OP limit", "Booking rolls over to the next day with a reason message", "Check 10; 16.1% of bookings moved in the stress test"],
        ["No feasible day in 7 days", "Request rejected: 'fully booked for the next 7 days'", "By design (code path); not triggered in the evaluation"],
        ["Critical case today", "Emergency quota slot if free", "17 emergency-quota bookings with 0 violations; check 4 for the red flag"],
        ["Emergency walk-in at the desk", "Always admitted and ahead of the queue", "Checks 8-9"],
        ["Unrecognised or empty symptoms", "HTTP 422 'Select at least one recognised symptom'", "By design (ValueError mapped to 422); not separately tested"],
        ["Invalid age, gender or date", "HTTP 422 from Pydantic validation", "By design; not separately tested"],
        ["Gemini unavailable", "Keyword matcher used and reported", "Check 2 (no key configured)"],
    ], [1.8, 2.5, 2.0]),
    ("h2", "Performance Testing"),
    ("p", "No formal latency or load benchmark was performed. Two observations exist: the activity log of the dashboard screen shows GET /dashboard answering in 112 ms and 233 ms on the development laptop with 740 bookings, and the project documentation states that the CBC solver takes a few milliseconds per booking (not independently measured here). The evaluation harness simulated 1,200 bookings plus 150 queues and 300 overbooking days on the same laptop, which indicates that the pipeline is light, but the run time was not recorded. Throughput under many concurrent users is unknown."),
    ("h2", "User Acceptance Testing"),
    ("p", "No user acceptance test with patients or hospital staff was conducted. The interface was reviewed only by the development team. A pilot with real OP desks is the most important missing validation."),
    ("h2", "Limits of the Testing Done"),
    ("b", ["No unit-test suite, no automated regression tests in a continuous-integration pipeline.",
           "Simulations use synthetic demand, locations, capacities and consultation times; only no-show outcomes are real.",
           "Severity is compared with a project-defined reference table, not with clinician judgement.",
           "Gemini mapping, concurrency, long-running WebSocket stability and security hardening were not tested."]),
]

# ------------------------------------------------------------------ results
SCREENS = [
    ("01_landing", "Landing page of MediQueue showing the three roles and the district network", "Landing page"),
    ("02_login", "Login screen with one-click demo accounts for patient, hospital desk and district administrator", "Login"),
    ("03_book_symptoms", "Step 1 of the booking wizard: the free-text description 'fever, cough, breathlessness since two days' was matched to symptoms by the keyword matcher", "Symptoms"),
    ("04_book_severity", "Step 2: severity result 'Severe' with the likely condition Bronchial Asthma (85%), Pneumonia (12%) and Tuberculosis (2%), advice, the suggested department Pulmonology and the clinical disclaimer; area and visit date follow", "Severity"),
    ("05_book_hospitals", "Step 3: the three ranked hospitals on the map (Axon Hospital 0.66 km, Government Chest Hospital 1.67 km, Nizam's Institute of Medical Sciences 1.77 km) with department-match and emergency badges and free slots", "Hospitals"),
    ("06_book_confirm", "Step 4: confirmation of the chosen hospital, severity and symptoms before the token is issued", "Confirm"),
    ("07_token_live", "Token page after booking: token 14 at Axon Hospital, position 11 (10 ahead), estimated wait 37 minutes, severity Severe, department Pulmonology, with the live indicator", "Token"),
    ("08_my_tokens", "My tokens list of the demo patient, with a banner reminding that one referral is waiting for consent, and the referral token at the receiving hospital", "My tokens"),
    ("09_referrals_patient", "Referrals screen as seen by the patient: an accepted referral with its new token at the receiving hospital, and a referral waiting for the patient's consent (consent / decline buttons)", "Referrals (patient)"),
    ("10_console_queue", "Hospital console of Adithya Hospital: 10 of 190 OP slots booked, 9 waiting, emergency quota 0 of 24, severity mix, and the waiting queue ordered by priority then token with estimated wait and no-show probability for each patient", "Console"),
    ("11_console_limits", "Limits and departments panel where the desk edits OP limit, emergency quota and departments", "Limits"),
    ("12_refer_modal", "Referral dialog opened from the console: department needed, ranked receiving hospitals that have the department with distance and free slots, then reason and notes", "Refer"),
    ("13_referrals_desk", "Referrals screen of the referring hospital (Axon Hospital desk): referrals in every state - pending consent, accepted and completed - with the consent / sent / accepted / completed tracker", "Referrals (desk)"),
    ("14_dashboard", "District dashboard: 60 hospitals, 740 bookings (8% of capacity), 637 waiting, average wait 14.9 minutes, load map, severity mix and per-hospital load table", "Dashboard"),
]


def screen_blocks(names=None, width=6.0):
    out = []
    for n, cap, _ in SCREENS:
        if names and n not in names:
            continue
        out.append(("f", ss(n), cap, width))
    return out


RESULTS = [
    ("h2", "Experimental Set-Up"),
    ("p", "All metrics come from the project's own artefacts: experiments/triage_metrics.json, experiments/noshow_metrics.json and experiments/eval/metrics.json (produced by ml/eval.py with seed 7). The machine was an Intel Core i5-1135G7 laptop with 7.8 GB RAM and no GPU. The network simulation used 1,200 patients over three days from random Hyderabad locations and 60 hospitals whose OP limits were scaled to 4% so that demand exceeded capacity; the queue simulation used 150 queues of 60 real held-out appointments; the overbooking simulation used 300 days with an OP limit of 40. Two diagnostics in the figures (the ROC curve and the severity confusion matrix) were recomputed with the same seeds and reproduce the stored metrics exactly (AUC 0.7281, agreement 55.15%)."),
    ("h2", "Model Performance"),
    ("h3", "Condition classifier"),
    ("t", "Condition classifier results", ["Test set", "n", "Top-1", "Top-3", "Macro-F1"], [
        ["Held-out combinations, 3 reported symptoms", "305", "91.15%", "99.34%", "0.8206"],
        ["Held-out combinations, all symptoms", "61", "100%", "100%", "1.0000"],
    ], [2.6, 0.6, 0.9, 0.9, 1.0]),
    ("f", ch("c01_condition_accuracy"), "Condition model accuracy on held-out symptom combinations", 4.6),
    ("p", "With three symptoms - closer to how patients actually report - the correct condition is first in 91.2% and in the top three in 99.3% of cases. The 100% score on full symptom lists comes from only 61 cases and should be read as an upper bound, because the dataset's symptom combinations are highly separable."),
    ("h3", "Severity"),
    ("t", "Severity results (912 cases, 304 combinations x 3 random 3-symptom subsets)", ["Metric", "Value"], [
        ["Exact agreement with reference acuity", "55.15%"],
        ["Under-triage (graded below reference)", "5.92%"],
        ["Graded at or above reference: mild / moderate / severe / critical", "100% / 100% / 80.65% / 100%"],
        ["Red-flag cases graded critical (9 cases)", "100%"],
        ["Demo case fever + cough + breathlessness", "severe"],
    ], [4.2, 2.1]),
    ("f", ch("c02_severity_by_level"), "Share of cases graded at or above the reference acuity, by reference level", 4.6),
    ("f", ch("c08_severity_confusion"), "Confusion matrix of predicted severity against reference acuity", 4.2),
    ("p", "The confusion matrix shows the system's behaviour: it is conservative. Of 303 mild-reference cases, 203 were graded moderate and 70 severe; of 300 moderate-reference cases, 57 became severe; the 30 critical-reference cases were all graded critical. The weak spot is the severe reference level: 54 of 279 severe cases were graded moderate (the source of the 5.92% under-triage), and 25 were graded critical. Exact agreement is low mainly because mild cases are lifted, which is the safe direction for a triage aid but would overload hospitals if used unchanged at scale."),
    ("h3", "No-show prediction and calibration"),
    ("t", "No-show model (22,105 held-out appointments)", ["Metric", "Value"], [
        ["Base no-show rate", "20.19%"], ["ROC-AUC", "0.7281"], ["Brier score (uncalibrated / calibrated)", "0.1441 / 0.1442"],
        ["Expected calibration error (uncalibrated / calibrated)", "0.0035 / 0.0029"],
    ], [4.2, 2.1]),
    ("f", ch("c09_noshow_roc_calibration"), "ROC curve and reliability diagram of the calibrated no-show model on the hold-out set", 6.0),
    ("p", "An AUC of 0.73 shows that no-shows are only moderately predictable from the available features. The model is, however, well calibrated (ECE 0.003): predicted probabilities match observed rates, which is what the overbooking and wait calculations require. Calibration changed the Brier score by 0.0001 only, so its benefit is small on this dataset."),
    ("h2", "System Performance on the Six Objectives"),
    ("t", "Measured results per objective", ["Objective", "Metric", "Result"], [
        ["1 Online booking across the district", "Simulated requests booked (1,200 patients, 60 hospitals, demand above capacity)", "100% (1,200 of 1,200)"],
        ["2 OP limits and emergency quotas", "Hard-cap / expected-attendance / emergency-quota violations", "0 / 0 / 0"],
        ["", "Bookings moved to a later day (400 requests/day vs 368 slots/day)", "193 (16.1%)"],
        ["", "Utilisation, fixed booking vs calibrated overbooking (limit 40, 300 days)", "79.35% -> 91.14%; overflow on 4% of days; +6.0 bookings/day"],
        ["3 Severity", "Condition top-1 / top-3 (3 symptoms); red-flag critical recall; under-triage", "91.2% / 99.3%; 100%; 5.9%"],
        ["4 Hospital recommendation", "Department match of the booked hospital", "97.75%"],
        ["", "Load spread (coefficient of variation) MediQueue vs nearest hospital", "0.138 vs 1.073"],
        ["", "Busiest hospital's day-1 load (% of limit) MediQueue vs nearest", "100% vs 587%"],
        ["", "Mean travel distance MediQueue vs nearest", "3.76 km vs 2.52 km"],
        ["5 Queue and wait", "Wait MAE: naive -> no-show-aware -> live update", "24.81 -> 9.44 -> 6.70 min"],
        ["6 Referrals", "Receiving hospital has the requested department (200 referrals); mean distance", "100%; 2.49 km"],
    ], [1.6, 3.3, 1.5]),
    ("f", ch("c03_utilisation"), "Utilisation under fixed booking and calibrated overbooking", 4.2),
    ("f", ch("c04_load_spread"), "Load spread across hospitals: MediQueue versus nearest-hospital policy", 5.4),
    ("f", ch("c05_wait_mae"), "Waiting-time estimation error", 4.4),
    ("f", ch("c06_severity_mix"), "Severity mix of the 1,200 simulated requests", 4.2),
    ("f", ch("c07_constraints"), "Constraint audit and roll-over in the stress test", 4.6),
    ("p", "Overbooking raised mean utilisation by 11.8 percentage points (79.35% to 91.14%) at the price of 6.0 extra bookings per day and an overflow (more attendees than the limit) on 4% of days. The recommendation policy trades distance (1.24 km more on average) for balance: with a nearest-hospital policy the busiest hospital received 587% of its limit, while with MediQueue no hospital exceeded 100%. The wait estimate improved from 24.81 minutes of mean absolute error for the naive 'position x consultation time' formula to 9.44 minutes when predicted no-shows are accounted for, and to 6.70 minutes after a mid-queue live update."),
    ("h2", "Parameter Analysis: the Overbooking Cap"),
    ("p", "The overbooking cap (MAX_OVERBOOK, 15% in the system) is the most consequential parameter, so it was varied in the same 300-day simulation (OP limit 40, the same held-out appointments and seed; scripts/sensitivity.py). The 15% row reproduces the stored result exactly."),
    ("t", "Effect of the overbooking cap (300 simulated days, limit 40)", ["Cap above limit", "Utilisation", "Days with overflow", "Mean extra bookings per day"], [
        ["0% (fixed booking)", "79.35%", "0.0%", "0.0"], ["5%", "83.27%", "0.0%", "2.0"], ["10%", "87.24%", "0.67%", "4.0"],
        ["15% (selected)", "91.14%", "4.0%", "6.0"], ["20%", "94.51%", "20.33%", "7.98"], ["30%", "96.68%", "39.0%", "9.7"],
    ], [1.6, 1.3, 1.6, 1.8]),
    ("f", ch("c10_cap_utilisation"), "Utilisation against the overbooking cap", 4.4),
    ("f", ch("c10_cap_overflow"), "Overflow days against the overbooking cap", 4.4),
    ("p", "Utilisation rises steadily with the cap, but overflow (more patients attending than the limit) stays below 1% up to a 10% cap, reaches 4% at 15% and jumps to 20% at 20% and 39% at 30%. The 15% cap was therefore chosen as the point where most of the gain is obtained while overflow is still rare; an 'overflow' day means that some patients wait longer, not that any hard cap was violated."),
    ("h2", "Output Screens"),
    ("p", "The following screens were captured from the running application at 1440x900 with real data in the database (60 hospitals, 740 bookings including the clearly marked sample patients, and the bookings and referrals created by the smoke test and the screenshot session)."),
] + screen_blocks() + [
    ("h2", "Sample Inputs and Outputs"),
    ("t", "Sample run from the smoke test and the booking wizard", ["Step", "Input", "Output"], [
        ["Free text", "fever, cough, breathlessness since two days", "Symptoms: breathlessness, cough, high_fever (keyword matcher)"],
        ["Triage", "the three symptoms", "Severe; Bronchial Asthma 85%, Pneumonia 12%, Tuberculosis 2%; department Pulmonology; advice 'Needs prompt medical attention today'"],
        ["Recommendation", "area Ameerpet, today, severe, Pulmonology", "1 Axon Hospital 0.66 km, 2 Government Chest Hospital 1.67 km, 3 Nizam's Institute of Medical Sciences 1.77 km"],
        ["Booking", "Axon Hospital, today", "Token 12 (smoke test) / 14 (screenshot session), position 11, about 36-37 min"],
        ["Call next", "desk presses Call next", "position 11 -> 10, wait 36 -> 32 min (pushed over WebSocket)"],
        ["Red flag", "chest pain + breathlessness", "Critical; emergency advice; emergency-quota slot"],
        ["Overflow", "OP limit 2, four bookings", "2 on the requested day, 2 on the next day"],
    ], [1.1, 2.3, 2.9]),
    ("h2", "Comparison with the Base Paper"),
    ("t", "Comparison with the base paper (different data and tasks)", ["Item", "Base paper [1]", "MediQueue"], [
        ["Data", "Private, about 10,000 appointments of three specialties, one Chilean hospital", "Public 110,522-appointment dataset (no-show), 304 symptom combinations, 60 OSM hospitals; simulated demand"],
        ["Prediction model", "SVM (best of five classifiers); metrics in its Table 2", "Gradient boosting + isotonic calibration; ROC-AUC 0.7281, ECE 0.0029"],
        ["Headline scheduling result", "Occupancy 56.29% vs 52.26% for the hospital's schedule", "Utilisation 79.35% (fixed) vs 91.14% (calibrated overbooking) in simulation"],
        ["Average attendance", "About 48%", "79.81% (no-show rate 20.19%)"],
        ["Added by MediQueue", "-", "Severity triage, hospital recommendation, emergency quota, live queue, referrals"],
    ], [1.3, 2.4, 2.6]),
    ("p", "**The two sets of numbers are not comparable.** The datasets differ (a specialty-restricted hospital sample with 48% attendance against a general population sample with about 80% attendance), the definitions of occupancy and utilisation differ, and one is real scheduling data while the other is a simulation with real no-show outcomes. The base paper's own comparison is against its hospital's actual schedule; MediQueue's is against fixed booking in a simulation. What can be said is qualitative: the base paper's finding that attendance probabilities raise occupancy [1] is consistent with our result that calibrated probabilities allow safe overbooking."),
    ("h2", "Analysis of Successful and Failure Cases"),
    ("b", ["**Successes:** red-flag cases (chest pain with breathlessness or sweating, coma, confusion, one-sided weakness, slurred speech) were always critical; no hospital exceeded its OP limit, expected-attendance limit or emergency quota; the load was spread evenly; the live update moved the displayed position and wait without a page reload.",
           "**Failure - severe cases graded lower:** 54 of 279 severe reference cases were graded moderate, because three symptoms with low weights and a classifier below 50% confidence do not trigger a higher level.",
           "**Failure - over-triage of mild cases:** 273 of 303 mild reference cases were graded moderate or severe, which inflates demand for urgent slots.",
           "**Failure - confusable conditions:** the macro-F1 of 0.82 on three-symptom queries shows that some conditions with overlapping symptoms are confused, although the correct condition is almost always in the top three (99.3%).",
           "**Failure - travel:** the balanced policy sends patients 1.2 km farther on average than the nearest hospital."]),
    ("h2", "Discussion of Limitations"),
    ("p", "The results are simulation results on public data. Severity is judged against a project-defined table; no clinician validated the thresholds. The no-show model comes from another country and ignores comorbidity flags at run time. The allocation is online and greedy. Hospital capacities are seeded. These limitations (Section 1.8) mean that the figures show that the method works as designed, not that it would perform identically in a real district."),
    ("h2", "Objectives versus Outcomes"),
    ("t", "Objectives versus outcomes", ["Objective", "Outcome", "Status"], [
        ["1 Online OP booking across hospitals in a district", "1,200 of 1,200 simulated requests booked across 60 hospitals; end-to-end booking verified in the UI", "Achieved (prototype, simulated demand)"],
        ["2 Daily OP limits and emergency quotas", "0 limit, attendance or quota violations; 193 of 1,200 bookings rolled over; utilisation 79.4% -> 91.1%", "Achieved"],
        ["3 Severity from symptoms", "91.2% top-1 / 99.3% top-3 condition accuracy; red-flag recall 100%; exact agreement with reference 55.2%, under-triage 5.9%", "Partly achieved - safe-leaning but not validated clinically"],
        ["4 Hospital recommendation", "97.75% department match; load CV 0.14 vs 1.07; +1.24 km travel", "Achieved"],
        ["5 Dynamic queue positions and waiting time", "WebSocket updates verified; wait MAE 24.8 -> 9.4 -> 6.7 min", "Achieved (simulated service times)"],
        ["6 Secure referrals and record sharing", "Consent gate verified; 200 of 200 simulated referrals reached a hospital with the department", "Achieved (no formal security audit)"],
    ], [2.0, 3.2, 1.1]),
]

# ------------------------------------------------------------------ chapters 9, 10
CONCLUSION = [
    ("h2", "Summary of the Work"),
    ("p", "MediQueue is a working prototype of a district-wide, AI-driven OP booking system. A patient describes symptoms and receives a severity grade with reasons; sees three ranked hospitals; is allocated to the best day within each hospital's OP limit and emergency quota, with controlled overbooking driven by calibrated no-show probabilities; and follows a live queue position and waiting time. Hospital desks run their queues and refer patients with consent; administrators watch the district. The system was built with free software on a laptop and evaluated with a seeded harness and an end-to-end smoke test."),
    ("h2", "Objectives Achieved"),
    ("p", "Five of the six objectives were achieved at prototype level and the third (severity) was partly achieved: the classifier and red-flag rules behave safely, but agreement with the project's reference table is only 55.15% and no clinician has validated the rules (see Section 8.9)."),
    ("h2", "Key Findings"),
    ("b", ["Taking the maximum of a symptom score, a condition acuity and red-flag rules gives a conservative severity grader: 100% red-flag recall and only 5.9% under-triage, at the cost of over-triaging mild cases.",
           "Calibrated no-show probabilities (ECE 0.003, AUC 0.73) make controlled overbooking safe: utilisation rose from 79.35% to 91.14% with overflow on 4% of days and no violations of hard caps.",
           "Spreading load by recommendation cut the coefficient of variation of hospital load from 1.07 to 0.14 and the busiest hospital's load from 587% to 100% of its limit, for 1.2 km more travel.",
           "A no-show-aware wait estimate reduced the mean error from 24.8 to 9.4 minutes, and 6.7 minutes after a live update, in simulation.",
           "The overbooking cap shows a clear trade-off: moving from 10% to 20% raises utilisation from 87.2% to 94.5% but multiplies overflow days from 0.7% to 20.3%; 15% was selected.",
           "A notify-then-refetch WebSocket design keeps all roles consistent with very little server code."]),
    ("h2", "Practical Applications"),
    ("b", ["District or city OP booking portals for government hospitals, reducing registration queues.",
           "Hospital OP desks that need a transparent, editable daily limit and emergency quota.",
           "District health administration dashboards for load balancing and referral tracking.",
           "A teaching platform for appointment scheduling under uncertainty."]),
    ("h2", "Known Limitations"),
    ("p", "The limitations of Section 1.8 apply to every conclusion: small symptom data, simulated demand and capacities, a foreign no-show dataset, greedy online allocation, no clinical validation, no unit-test suite, no load or security testing, and no user study."),
]

FUTURE = [
    ("h2", "Improvements to the Existing Modules"),
    ("b", ["**Clinical validation of severity.** Have clinicians review the score thresholds, acuity table and red-flag rules, and evaluate against labelled triage records; adopt an established scale such as the Emergency Severity Index [19] for the reference.",
           "**Better data.** Replace the 304-combination symptom dataset with a larger, locally relevant dataset; retrain the no-show model on local appointment data (also removing the non-commercial licence constraint).",
           "**Batch re-optimisation.** Re-solve the day allocation for all waiting bookings overnight so that the plan approaches the global optimum, keeping the online step for immediate answers.",
           "**Richer no-show features.** Use patient history, distance and weather, and collect the SMS and comorbidity inputs that are currently defaulted."]),
    ("h2", "Additional Features"),
    ("b", ["Time-of-day slots and doctor-level schedules inside a day.", "Telugu and Hindi interfaces and voice input.", "SMS and WhatsApp reminders, which also reduce no-shows.",
           "Integration with hospital information systems and national health-ID records for referral summaries.", "Appointment rescheduling and cancellation by patients."]),
    ("h2", "Scalability and Deployment"),
    ("b", ["Move from SQLite to PostgreSQL, run several API workers, and replace the in-memory WebSocket hub with a message broker such as Redis.",
           "Containerise the application and add continuous integration with unit, API and load tests.",
           "Replace the development JWT secret with managed secrets, add rate limiting, audit logs and encryption at rest.",
           "Run a pilot with a small number of hospitals and measure real waiting time, no-show rate and patient satisfaction."]),
    ("h2", "Further Research"),
    ("b", ["Fairness analysis of triage and allocation across age, gender and locality.", "Joint optimisation of patient travel, hospital load and waiting time as a multi-objective problem.",
           "Learning the urgency weights from outcomes instead of fixing them.", "Studying acceptability with patients and staff, in the manner of the qualitative study cited in the literature survey [5]."]),
]

# ------------------------------------------------------------------ document 10 (scope and limitations)
from .content_1 import SCOPE_IN, SCOPE_OUT, ASSUMPTIONS, LIMITATIONS  # noqa: E402

SCOPE_DOC = [
    ("h1", "Introduction"),
    ("p", "This document states what MediQueue covers, what it deliberately does not, the assumptions under which the results hold and the honest limitations of the work. It is written so that a reader can judge how far the reported numbers can be trusted."),
    ("h1", "Scope of the Project"),
    ("h2", "Project boundary"),
    ("p", "MediQueue is an outpatient booking and queue-management system for one district. It starts when a patient describes symptoms and ends when the patient has been seen, marked as a no-show or referred."),
    ("h2", "In scope"),
    ("b", SCOPE_IN),
    ("h2", "Out of scope"),
    ("b", SCOPE_OUT),
    ("h2", "Objectives covered"),
    ("t", "Scope by objective", ["Objective", "Covered by", "Depth"], [
        ["1 Online booking across hospitals", "Booking wizard and POST /api/bookings", "Full prototype"],
        ["2 OP limits and emergency quotas", "Integer programme, console Limits panel", "Full prototype"],
        ["3 Severity from symptoms", "Triage service", "Prototype; not clinically validated"],
        ["4 Hospital recommendation", "Recommend service", "Full prototype"],
        ["5 Dynamic queue and wait", "Queue service and WebSocket hub", "Full prototype"],
        ["6 Secure referrals", "Referral routes and screens", "Prototype; consent gate only"],
    ], [2.2, 2.4, 1.7]),
    ("h1", "Assumptions"),
    ("b", ASSUMPTIONS),
    ("h1", "Limitations"),
    ("b", LIMITATIONS),
    ("h1", "Hardware and Data Constraints"),
    ("p", "All work was done on an Intel Core i5-1135G7 laptop with 7.8 GB of RAM and no GPU. This shaped the choice of small, classical models and an integer programme with seven variables. The symptom data are limited to 304 unique combinations; the no-show data are 110,522 appointments from another country; the hospital list is real (OpenStreetMap) but the capacities are seeded. Anything not implemented is listed in Chapter 'Out of scope' and in the future-scope document."),
    ("h1", "What Was Not Measured"),
    ("b", ["Latency and throughput under load; concurrent WebSocket capacity.", "Security beyond role checks and consent gating.", "The Gemini free-text mapper (no key available in this run).",
           "Real user satisfaction, real waiting times, real no-show rates in the district.", "Agreement with clinician triage."]),
]

# ------------------------------------------------------------------ appendices
APP_B = [
    ("h2", "Installation"),
    ("n", ["Install Python 3.11 and Node.js.", "Open the project folder 8.ProjectCode and run setup.bat; it creates the virtual environment, installs the Python and npm packages and creates .env.",
           "(Optional) add GEMINI_API_KEY to .env for free-text symptom mapping; otherwise the keyword matcher is used.", "Run run.bat: the API starts on port 8215 and the web app on port 5215, and the browser opens http://localhost:5215."]),
    ("h2", "User Guide"),
    ("t", "Demo accounts (password demo1234)", ["Role", "Email"], [["Patient", "patient@mediqueue.app"], ["Hospital OP desk", "desk1@mediqueue.app ... desk60@mediqueue.app"], ["District administrator", "admin@mediqueue.app"]], [2.0, 4.3]),
    ("b", ["**Patient:** log in, choose Book a visit, type or pick symptoms, press Check severity, choose the area and date, press Suggest hospitals, pick one, confirm, and watch the token page for position and wait.",
           "**Hospital desk:** open Hospital console, press Call next to bring in the next patient, mark Done or No-show, use Emergency for walk-ins, Limits to change the OP limit, emergency quota and departments, and Refer to send a patient to another hospital.",
           "**District administrator:** open District dashboard for the load map, severity mix and the per-hospital table; open Referrals to follow referral status.",
           "**Verification:** with the API running, python scripts/smoke_test.py runs the 15-check end-to-end test; python ml/eval.py regenerates experiments/eval/metrics.json."]),
]

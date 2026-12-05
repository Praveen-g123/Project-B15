# REPORT_FACTS - MediQueue (single source of truth for all documents)

Project: AI-Driven Distributed OP Booking System with Intelligent Disease Severity Analysis and Dynamic Queue Position System.
Batch CSDS-B-B15. Guide: Mrs J. Ashwini Reddy. Students: G. Praveen Kumar (23K91A6768), K. Akshaya (23K91A6784),
G. Akshaya (23K91A6767), N. Dheeraj Kumar (23K91A67C4). Department of CSE (Data Science). College/Principal/HOD/academic year: unknown -> placeholders.
Base paper: "Smart Medical Appointment Scheduling: Optimization, Machine Learning, and Overbooking to Enhance Resource Utilization", IEEE Access, 2024, DOI 10.1109/access.2024.3349953.

## Measurement machine
Intel Core i5-1135G7 @ 2.40 GHz (4 cores / 8 threads), 7.8 GB RAM, Windows 11 Home, no GPU used. Python 3.11, Node.js.

## Architecture
React 19 + Vite 7 + Tailwind 4 + Leaflet/OpenStreetMap + framer-motion (port 5215) -> /api REST + /api/ws WebSocket (Vite proxy) -> FastAPI (port 8215)
with routes (auth, hospitals/triage/recommend, bookings, console, referrals, dashboard) and services (triage, noshow, scheduling, recommend, queue) -> SQLite (data/app.db, SQLAlchemy) ;
models/triage_model.joblib, models/noshow_model.joblib. Auth: JWT + bcrypt, roles patient / staff / admin. Gemini (optional) maps free-text symptoms; keyword matcher fallback.
Codebase: ~6,434 lines across backend/app, frontend/src, ml, scripts.

## Endpoints (from routes)
GET /api/health ; WS /api/ws/hospital/{hid}
POST /api/auth/login, POST /api/auth/register, GET /api/auth/me
GET /api/hospitals, GET /api/specialties, GET /api/hospitals/{hid}, PATCH /api/hospitals/{hid}, GET /api/symptoms,
POST /api/triage/map-text, POST /api/triage, POST /api/recommend
POST /api/bookings, GET /api/bookings/mine, GET /api/bookings/{bid}
GET /api/console/{hid}, POST /api/console/{hid}/call-next, POST /api/console/bookings/{bid}/status, POST /api/console/{hid}/emergency
GET /api/referrals/targets, POST /api/referrals, GET /api/referrals, POST /api/referrals/{rid}/consent|accept|complete|decline
GET /api/dashboard

## Database (SQLAlchemy models, db.py)
hospitals(id, osm_id, name, lat, lon, address, ownership, specialties, has_emergency, op_limit, emergency_quota, avg_consult_min, op_start)
users(id, name, email, password_hash, role, hospital_id FK, age, gender, phone)
bookings(id, hospital_id FK, patient_id FK, patient_name, age, gender, date, requested_date, token, kind, uses_quota, severity, priority, symptoms JSON, condition, specialty, noshow_prob, status, notes, is_sample, referral_id, created_at, called_at, completed_at)
referrals(id, booking_id FK, patient_id FK, patient_name, from_hospital_id FK, to_hospital_id FK, specialty, reason, summary JSON, consent, consent_at, status, new_booking_id, created_by FK, created_at, updated_at)

## Algorithms (as implemented)
- Triage: multinomial logistic regression on multi-hot symptom vectors (133 symptoms in model, 131 selectable in UI; 41 conditions), unique combinations split 80/20
  (243 train / 61 test combinations), training augmented with random symptom subsets (5,103 rows). Severity = max(symptom-weight band [<8 mild, 8-14 moderate, 15-23 severe, >=24 critical],
  condition baseline acuity if confidence >= 50%, red-flag rules).
- No-show: HistGradientBoosting + isotonic calibration; features age, is_female, lead_days, weekday, sms_received, scholarship, hypertension, diabetes, alcoholism, handicap.
- Allocation: PuLP/CBC integer programme over 7-day horizon, one binary variable per day; constraints expected attendance E_d + (1-p) <= op_limit, count n_d+1 <= floor(op_limit*(1+MAX_OVERBOOK)) (MAX_OVERBOOK = 0.15);
  objective min urgency_weight*delay_days + 5*bookings_over_limit; urgency weights critical 100 / severe 20 / moderate 6 / mild 3. Critical same-day uses emergency quota first.
- Recommendation: score = weighted sum of distance exp(-km/8), specialty match, availability, emergency capability; weights depend on severity; top 3.
- Queue: order emergency > critical > severe > moderate/mild, then token; wait = sum_{ahead}(1-p_noshow)*consult_min; consult_min blends mean of last 10 real consults once >=3.
- Referral state machine: pending_consent -> sent -> accepted -> completed (or declined); summary hidden until consent.

## Datasets
Disease Symptom Prediction (Kaggle, CC BY-SA 4.0; dataset.csv 632 KB, Symptom-severity.csv); Doctor's Specialty Recommendation (Kaggle, CC BY-SA 4.0);
Medical Appointment No Shows (Kaggle, CC BY-NC-SA 4.0; KaggleV2-May-2016.csv 10.7 MB; 88,417 train / 22,105 test = 110,522 rows; base no-show rate 20.19%);
Hyderabad hospitals from OpenStreetMap (ODbL): 973 raw records, 60 selected (OP limits 40-250 seeded, emergency quotas 8-15%, consult 3-4.5 min; seed 2024).
Sample patients are synthetic "Sample patient N" records generated at startup (736 for 2026-10-31 in this run), flagged is_sample.

## Metrics (experiments/**/metrics.json, ml/eval.py seed 7)
| Item | Value |
|---|---|
| Condition model, 3 reported symptoms (n=305): top-1 / top-3 / macro-F1 | 91.15% / 99.34% / 0.8206 |
| Condition model, full symptoms (n=61): top-1 / top-3 / macro-F1 | 100% / 100% / 1.0 (small, duplicate-free combinations; optimistic) |
| Severity cases evaluated | 912; agreement with reference acuity 55.15%; under-triage 5.92% |
| At-or-above reference by level | mild 100%, moderate 100%, severe 80.65%, critical 100% |
| Red-flag critical recall | 100% |
| No-show model ROC-AUC | 0.7281 |
| Brier uncal / cal | 0.1441 / 0.1442 |
| ECE uncal / cal | 0.0035 / 0.0029 |
| Network simulation | 1,200 requests, 60 hospitals, 1,200 booked (100%); by severity mild 111, moderate 551, severe 459, critical 79 |
| Stress test (capacity scale 0.04) | demand 400/day vs capacity 368/day; moved to later day 193 (16.08%); emergency-quota bookings 17; hard-cap / expected-attendance / quota violations 0 / 0 / 0 |
| Overbooking (limit 40, 300 days) | utilisation 79.35% -> 91.14%; overflow days 4%; mean extra bookings/day 6.0 |
| Recommendation | specialty match 97.75%; mean distance 3.76 km vs 2.52 km nearest; load CV 0.138 vs 1.073; max load 1.00 vs 5.87 |
| Queue wait MAE (150 queues x 60 patients, mean consult 4.0 min) | naive 24.81 -> no-show-aware 9.44 -> after live update 6.70 min |
| Referrals | 200 cases, specialty match 100%, mean distance 2.49 km |
| Demo case "fever, cough, breathlessness" | severe (likely Bronchial Asthma, Pulmonology) |

Comparison note: base paper uses its own appointment data and ILP/overbooking in a single clinic; datasets and tasks differ, so numbers are not directly comparable.
The base-paper PDF's own numeric results are NOT reproduced in this document set unless quoted from the PDF text.

## Tests (scripts/smoke_test.py, run 2026-10-31 against live API)
15/15 checks passed: network of 60 hospitals; free-text mapping (keyword); severity severe; red-flag chest pain+breathlessness -> critical; 3 hospitals suggested;
booking token 12 at Axon Hospital (position 11, ~36 min); call-next live WebSocket update (11 -> 10, 36 -> 32 min); emergency inserted ahead; console shows emergency first;
OP limit 2 overflow to next day; referral waits for consent and hides summary; consent -> accepted -> completed; patient sees referral booking; role checks (patient blocked from dashboard, desk blocked from other consoles); dashboard totals.
No pytest unit-test suite exists in the repository (gap, stated honestly). Response times were not formally benchmarked (dashboard GET observed 112-233 ms in the UI log; allocation solve "a few ms" per docs, not measured separately).
Security/UAT: role-based access verified by smoke test; no penetration or user-acceptance study was performed.

## Screenshot inventory (docs/screenshots, 1440x900, real data, captured 2026-10-31)
01_landing, 02_login, 03_book_symptoms, 04_book_severity (full page), 05_book_hospitals (full page, map + 3 ranked hospitals), 06_book_confirm, 07_token_live (full page),
08_my_tokens, 09_referrals_patient, 10_console_queue (full page), 11_console_limits, 12_refer_modal, 13_referrals_desk (full page), 14_dashboard (full page; 60 hospitals, 740 bookings, avg wait 14.9 min).

## Known gaps
No real hospital data (synthetic sample patients, seeded OP limits); no clinical validation; severity agreement with reference acuity only 55.15% (under-triage 5.92%);
Gemini free-text mapping not exercised (no key; keyword fallback used); no load/performance benchmark; no unit-test suite beyond smoke test; no user study.

## Additions (documentation run)
### Base paper facts (extracted from Documentary/BASEPAPER_*.pdf)
Valenzuela-Nunez, Latorre-Nunez, Troncoso-Espinosa, IEEE Access vol. 12, 2024. Data: ~340,000 records of Hospital Dr. Guillermo Grant Benavente (Concepcion, Chile), first half of 2021; three specialties with >10% non-attendance
(Neurology, Gynecology, Otorhinolaryngology) -> 10,000 appointments, private. Classifiers compared: decision tree, neural network, SVM, linear/logistic model, naive Bayes; SVM chosen (best recall, F-measure, AUC). Train Jan-Apr, validate May, test June 2021.
ILP: 15-minute slots, 8 h day (32 slots), one consultation room, k = 2 patients per slot, probability sum limit maxPrb 120%, alpha_k=2 = 0.5 best occupancy; patient types priority / first-time / regular. Result: average occupancy 56.29% vs 52.26% for the hospital; average attendance ~48%; optimal solution GAP 0.00%.

### Severity confusion matrix (ml/eval.py seed 7 reproduced; rows reference mild/moderate/severe/critical, cols predicted)
mild [30, 203, 70, 0]; moderate [0, 243, 57, 0]; severe [0, 54, 200, 25]; critical [0, 0, 0, 30]. Diagonal 503/912 = 55.15%. Under-triage = 54/912 = 5.92%.
NOTE: severity evaluation covers all 304 unique combinations (3 random 3-symptom subsets each), including combinations seen by the classifier in training.

### Overbooking cap sensitivity (scripts/sensitivity.py -> experiments/eval/overbook_sensitivity.json; limit 40, 300 days, seed 7)
cap 0%: util 79.35%, overflow 0.0%, +0.0 | 5%: 83.27%, 0.0%, +2.0 | 10%: 87.24%, 0.67%, +4.0 | 15%: 91.14%, 4.0%, +6.0 (matches stored) | 20%: 94.51%, 20.33%, +7.98 | 30%: 96.68%, 39.0%, +9.7

### Recomputed diagnostics (scripts/make_charts.py)
No-show ROC-AUC recomputed on the same hold-out split = 0.7281 (n = 22,105), matching noshow_metrics.json.

### Screenshot session (31 Oct 2026)
Extra real data created through the API: referrals #5 (pending consent, patient consent button visible) and #6 (consented, accepted: new token 11 at Government Chest Hospital); referrals #1-#4 completed (smoke test).
Screens 08, 09, 12, 13 recaptured after this. Console screenshot: Adithya Hospital, 10/190 booked, 9 waiting, quota 0/24. Token screenshot: token 14 at Axon Hospital, position 11, 37 min.

### Tooling notes
Generated with python-docx / python-pptx / matplotlib; page counts and PDFs via Microsoft Word COM. Documents: 17.Final Document = 86 pages; IEEE paper = 6 pages (Word, 5.5-6.5 target).

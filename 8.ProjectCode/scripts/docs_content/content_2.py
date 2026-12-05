"""Methodology, novelty, design and implementation content (chapters 5 and 6 plus standalone documents 9, 11, 12)."""
from .common import dg, ch, ss

# ------------------------------------------------------------------ diagram explanations (document 11 and chapter 5)
DIAGRAMS = [
    ("01_system_architecture", "System architecture of MediQueue", 6.2,
     "The system has three tiers. The React single-page application (port 5215) talks to a FastAPI service (port 8215) through REST and one WebSocket endpoint; in development the Vite proxy forwards /api so the browser sees a single origin. The FastAPI tier has six route modules (auth, hospitals with triage and recommendation, bookings, console, referrals, dashboard) and five services: triage, no-show prediction, scheduling (the integer programme), recommendation and queue (ordering, wait estimate and the WebSocket hub). State lives in a SQLite database; the two trained models are joblib files loaded once. Gemini (optional), OpenStreetMap tiles and a Cloudflare tunnel (for phone access) are the only external services."),
    ("02_high_level_workflow", "High-level workflow", 6.2,
     "A patient describes symptoms, receives a severity grade, sees three ranked hospitals, and obtains a token on a day chosen by the allocator. After booking, the queue module re-estimates positions whenever the hospital desk calls a patient, marks a no-show or inserts an emergency. Referrals and the district dashboard read the same bookings table, so every role sees one consistent state. Critical cases follow a shortened path: emergency advice, emergency-capable hospitals only and the same-day emergency quota."),
    ("03_dfd_level0", "Data flow diagram, level 0 (context)", 6.0,
     "At level 0 MediQueue is one process with four external entities: the patient, the hospital OP desk or doctor, the district administrator and the receiving hospital. The optional Gemini service exchanges free text for symptom keys. The patient sends symptoms and booking requests and receives severity, hospital suggestions, a token and live waiting time; the desk sends queue actions and receives the queue; the administrator receives district aggregates; the receiving hospital accepts and completes referrals and receives the referral summary after consent."),
    ("04_dfd_level1", "Data flow diagram, level 1", 6.2,
     "Level 1 splits the system into six processes: triage (1.0), hospital recommendation (2.0), day allocation and token issue (3.0), live queue and wait (4.0), referral management (5.0) and console and dashboard (6.0). Four data stores are used: ML models (D4), hospitals and users (D1), bookings (D2) and referrals (D3). Triage reads the models, recommendation reads hospitals and today's load, allocation inserts into bookings, the queue reads bookings, and referral management reads and writes referrals and creates a booking at the receiving hospital."),
    ("05_dfd_level2", "Data flow diagram, level 2 (process 3.0)", 6.2,
     "Process 3.0 is expanded into six steps. The no-show probability p is predicted from age, gender, lead time and weekday (3.1). For each of the next seven days the number of bookings n_d and the expected attendance E_d are read (3.2). The integer programme (3.3) selects a day, unless a critical same-day request can use the emergency quota (3.4). The token is issued and the booking stored (3.5) and the queue hub is notified (3.6) so that connected clients refetch."),
    ("06_uml_class_diagram", "UML class diagram", 6.2,
     "The four persistent classes (Hospital, User, Booking, Referral) correspond one-to-one to the database tables. A hospital has many bookings and many staff users; a booking belongs to one hospital and at most one referral. The four service classes encapsulate behaviour: TriageService.classify grades severity, SchedulingService.allocate chooses the day, RecommendService.recommend ranks hospitals and QueueService computes position and wait and notifies the hub. SchedulingService writes bookings and QueueService orders them."),
    ("07_sequence_diagram", "Sequence diagram for booking and live queue", 6.4,
     "The sequence shows the main flow. The patient posts symptoms to /api/triage, then the location and date to /api/recommend, then the chosen hospital to /api/bookings. The booking route asks the scheduling service to allocate a day; the service reads day statistics from SQLite, solves the integer programme and returns the day. The route inserts the booking, notifies the queue hub, which pushes queue_changed to all connected WebSocket clients, and the patient's token page refetches its position and wait estimate."),
    ("08_use_case_diagram", "Use-case diagram", 5.8,
     "Patients register, describe symptoms, view severity, get hospital suggestions, book a token, watch the live position and give referral consent. Hospital desk staff run the queue, mark done or no-show, insert emergencies, set limits and departments and create referrals. The district administrator views the dashboard and monitors referrals. The receiving hospital accepts and completes referrals."),
    ("09_er_diagram", "Entity-relationship diagram", 6.0,
     "The schema has four tables. hospitals holds the network (location, specialties as a comma-separated list, emergency capability, OP limit, emergency quota, average consultation minutes). users holds patients, staff and administrators and links staff to one hospital. bookings holds each token with its severity, priority, symptoms, predicted condition, no-show probability and lifecycle timestamps. referrals links a booking, a source and a target hospital, a JSON summary and the consent state."),
    ("10_flowchart_allocation", "Flowchart of the day-allocation algorithm", 5.4,
     "The core algorithm first checks whether a critical request for today can take an emergency-quota slot. Otherwise, for each of seven days it counts bookings and expected attendance, marks the days that satisfy both the expected-attendance limit and the 15% hard cap, and rejects the request if none is feasible. The integer programme then picks the single day that minimises urgency-weighted delay plus a penalty for exceeding the OP limit."),
    ("11_flowchart_severity", "Flowchart of the severity classification logic", 5.6,
     "Three independent signals are computed from the selected symptoms: the symptom-weight score band, the baseline acuity of the likely condition (if the classifier is at least 50% confident) and the red-flag rules. The final severity is the maximum of the three. The department comes from the condition-to-specialist table, the queue priority from the severity, and critical results trigger emergency advice and the emergency quota."),
]


def diagram_blocks(include_text=True):
    out = []
    for name, cap, w, text in DIAGRAMS:
        out.append(("f", dg(name), cap, w))
        if include_text:
            out.append(("p", text))
    return out


# ------------------------------------------------------------------ methodology (document 9 and chapter 6)
METHOD = [
    ("h2", "Overall Methodology"),
    ("p", "The methodology follows the patient's journey. Each stage consumes the output of the previous stage, and every stage can be evaluated on its own, which is how the evaluation harness is organised."),
    ("n", ["**Symptom capture.** The patient selects from 131 symptoms or types free text; Gemini (or a keyword and synonym matcher when no key is available) maps the text to vocabulary keys, and the interface states which matcher ran.",
           "**Severity triage.** A symptom-weight score, a logistic-regression condition classifier and red-flag rules are combined by taking the maximum severity; the likely condition also yields a department.",
           "**Hospital recommendation.** Every hospital is scored on distance, specialty match, free slots on the chosen day and emergency capability, with weights that depend on severity; the top three are returned.",
           "**Day allocation.** A calibrated no-show probability is predicted, and a seven-variable integer programme chooses the booking day within the OP limit, the overbooking cap and the emergency quota.",
           "**Live queue.** Waiting patients are ordered by priority and token; the estimated wait discounts expected no-shows; every change is pushed over WebSockets.",
           "**Referral.** A patient can be referred to another hospital with a summary that is released only after consent."]),
    ("h2", "Dataset"),
    ("t", "Datasets, sizes and splits", ["Dataset", "Size", "Split / use", "Source and licence"], [
        ["Disease Symptom Prediction", "41 conditions, 133 symptom columns in the model, 304 unique symptom combinations", "Unique combinations split 80/20: 243 train, 61 test; training rows augmented to 5,103", "Kaggle, CC BY-SA 4.0"],
        ["Symptom-severity weights", "Weights 1-7 per symptom", "Used directly in the score", "Same dataset"],
        ["Doctor's Specialty Recommendation", "Condition to specialist table", "Normalised to 14 departments", "Kaggle, CC BY-SA 4.0"],
        ["Medical Appointment No Shows", "110,522 appointments (base no-show rate 20.19%)", "Stratified 80/20: 88,417 train, 22,105 test", "Kaggle, CC BY-NC-SA 4.0"],
        ["Hyderabad hospitals", "973 raw OSM records, 60 selected", "Seeded OP limits (40-250), quotas (8-15%), consult 3-4.5 min", "OpenStreetMap, ODbL"],
    ], [1.5, 1.9, 1.8, 1.1]),
    ("h2", "Data Preprocessing"),
    ("b", ["**Symptoms:** names are lower-cased and underscores normalised; two dataset artefacts (the 'prognosis' column and a mis-spelt urine-odour symptom) are hidden from users; each case becomes a multi-hot vector over the symptom vocabulary.",
           "**Augmentation:** because patients rarely report every symptom, each training combination is expanded with random subsets of at least two symptoms (seeded), growing the 243 training combinations to 5,103 rows.",
           "**Conditions and departments:** condition names are cleaned (for example the vertigo and haemorrhoid spellings) and the specialist names are normalised to 14 departments.",
           "**No-show data:** age is clipped to 0-100, gender becomes is_female, lead time is the number of days between scheduling and appointment (rows with negative lead time are removed), weekday is taken from the appointment date, and the comorbidity, scholarship and SMS flags are kept as binary features."]),
    ("h2", "Algorithm Choice and Justification"),
    ("t", "Why each algorithm was chosen", ["Task", "Algorithm", "Reason"], [
        ["Condition from symptoms", "Multinomial logistic regression (C = 2.0, max_iter = 2000)", "Small data (243 combinations); linear model on binary features is stable, fast and gives probabilities for the 50% confidence rule; no GPU"],
        ["No-show probability", "Histogram gradient boosting (200 iterations, depth 6, learning rate 0.08) + isotonic calibration [18]", "Tabular data with non-linear effects (lead time, age); a scheduler needs calibrated probabilities, not only a ranking [11]"],
        ["Day allocation", "0-1 integer programme (PuLP / CBC) [21]", "Directly expresses limits, overbooking cap and urgency trade-off; seven variables solve in milliseconds; extends the base paper's ILP [1]"],
        ["Hospital ranking", "Weighted score with severity-dependent weights", "Transparent and explainable; each result lists its reasons"],
        ["Wait estimate", "Expected value of service time of patients ahead", "Closed form, instantly recomputed on every queue event"],
    ], [1.3, 2.3, 2.7]),
    ("p", "A deep language or vision model was deliberately not used for severity: with 304 symptom combinations it would over-fit, and clinicians need explanations. The base paper's SVM [1] was not reused for no-shows because gradient boosting handled the 110,522-row tabular data directly and could be calibrated with isotonic regression."),
    ("h2", "Mathematical Formulation"),
    ("p", "**Severity.** Let S be the set of selected symptoms with weights w_s in 1..7 and score = sum of w_s. The score band gives level L1 (below 8 mild, 8-14 moderate, 15-23 severe, 24 or more critical). If the top condition c has probability at least 0.5, its baseline acuity a(c) gives L2 = a(c); red-flag rules give L3. The final severity is"),
    ("eq", "severity = max( L1, L2, L3 ),  with mild < moderate < severe < critical"),
    ("p", "**Expected attendance and feasibility.** For day d let n_d be the active bookings, p_i the calibrated no-show probability of booking i and E_d = sum(1 - p_i) the expected attendance. For a new booking with no-show probability p and hospital OP limit C, day d is feasible if"),
    ("eq", "E_d + (1 - p) <= C   and   n_d + 1 <= floor( 1.15 * C )"),
    ("p", "**Day allocation.** With binary x_d (one per day of the seven-day horizon), urgency weight w_sev (critical 100, severe 20, moderate 6, mild 3) and delay i days from the requested day, the programme is"),
    ("eq", "minimise  sum_d x_d * ( w_sev * i_d + 5 * max(0, n_d + 1 - C) )   subject to  sum_d x_d = 1,  x_d in {0,1},  feasibility of the chosen day"),
    ("p", "Urgent patients (large w_sev) therefore accept an overbooked slot today, whereas mild patients move to a day with room. If no day is feasible the request is rejected with a clear reason."),
    ("p", "**Hospital score.** For hospital h at distance D km, with specialty score m in {0, 0.5, 1}, availability a = free slots / OP limit and emergency flag e,"),
    ("eq", "score = w_d * exp(-D / 8) + w_s * m + w_a * a + w_e * e"),
    ("p", "with weights (w_d, w_s, w_a, w_e) of (0.35, 0.30, 0.35, 0) for mild, (0.30, 0.40, 0.30, 0) for moderate, (0.30, 0.40, 0.15, 0.15) for severe and (0.55, 0.10, 0.05, 0.30) for critical cases. Moderate and severe cases are never sent to a hospital without the department, and critical cases only to emergency-capable hospitals. Distance is the haversine great-circle distance."),
    ("p", "**Waiting time.** For a patient at queue position k with patients q_1..q_(k-1) ahead and mean consultation time m minutes,"),
    ("eq", "wait = m * sum_{j < k} ( 1 - p_j )"),
    ("p", "where m starts as the hospital's configured value and becomes 0.5 * (mean of the last 10 real consultation times today) + 0.5 * (configured value) once at least three consultations are recorded."),
    ("h2", "Model Architecture and Training"),
    ("b", ["**Condition classifier:** multinomial logistic regression over a 133-dimensional multi-hot vector with 41 output classes; trained on the 5,103 augmented rows; saved to models/triage_model.joblib with its vocabulary. On held-out combinations with three reported symptoms it reaches 91.15% top-1, 99.34% top-3 and 0.8206 macro-F1 (n = 305); with all symptoms 100% on 61 cases.",
           "**No-show model:** histogram gradient boosting wrapped in three-fold isotonic calibration (CalibratedClassifierCV); trained on 88,417 rows with features age, is_female, lead_days, weekday, sms_received, scholarship, hypertension, diabetes, alcoholism and handicap; ROC-AUC 0.7281, Brier 0.1442 and expected calibration error 0.0029 on 22,105 held-out rows (ECE before calibration 0.0035).",
           "**Reproducibility:** both trainers use fixed seeds (42), and the network evaluation uses seed 7."]),
]

# ------------------------------------------------------------------ novelty
NOVELTY = [
    ("h2", "What the Base Paper Does"),
    ("p", "The base paper [1] schedules patients into 15-minute slots of one consultation room with an ILP that maximises expected utility; attendance propensity comes from an SVM trained on private data of one Chilean hospital (10,000 appointments, three specialties). Patients are ordered by type (priority, first-time, regular), at most two patients share a slot and the sum of attendance probabilities per slot is limited to 120%."),
    ("h2", "What Is New in MediQueue"),
    ("t", "Base paper versus MediQueue", ["Aspect", "Base paper [1]", "MediQueue"], [
        ["Setting", "One hospital, three specialties", "A district network of 60 hospitals and 14 departments"],
        ["Who decides urgency", "Fixed patient types (priority / first-time / regular)", "Severity from symptoms: symptom score + classifier + red flags; critical cases get an emergency quota"],
        ["Where to go", "Not considered", "Top-3 hospital recommendation by severity, distance, specialty and free slots"],
        ["What is allocated", "Time slots in a weekly schedule (batch)", "A booking day and queue order per request (online, seven-day horizon)"],
        ["No-show model", "SVM chosen from five classifiers; private data", "Gradient boosting + isotonic calibration on a public 110,522-row dataset; calibration error reported"],
        ["Overbooking control", "Alpha parameter, at most 2 per slot, 120% probability sum", "Expected attendance <= OP limit, hard cap 15% above the limit, penalty on exceeding the limit"],
        ["Live information", "None", "WebSocket queue updates and a no-show-aware wait estimate re-calibrated from real consultation times"],
        ["Referral", "None", "Consent-gated referral workflow with status tracking"],
        ["Evidence", "Occupancy 56.29% vs 52.26% (hospital data)", "Seeded simulation of all six objectives plus an end-to-end smoke test"],
    ], [1.2, 2.3, 2.8]),
    ("p", "The comparison is one of scope, not of numbers: the two systems use different data, define utilisation differently and solve different problems, so MediQueue's utilisation of 91.1% (attended patients divided by the OP limit in a 300-day simulation) must not be read as 'better than 56.29%'."),
]

KEY_CONTRIBUTIONS_BLOCK = [("h2", "Key Contributions")]

# ------------------------------------------------------------------ chapter 5: system design
DESIGN5 = [
    ("h2", "Overall System Architecture"),
    ("p", "MediQueue follows a three-tier architecture (shown in the architecture figure below). The presentation tier is a React application; the application tier is a FastAPI service that exposes REST endpoints and one WebSocket channel per hospital; the data tier is a SQLite database and two joblib model files. Services are plain Python modules with no hidden state other than cached models and the in-memory WebSocket hub, which keeps them easy to test and reason about."),
    ("f", dg("01_system_architecture"), "System architecture", 6.2),
    ("h2", "High-Level Workflow"),
    ("p", DIAGRAMS[1][3]),
    ("f", dg("02_high_level_workflow"), "High-level workflow", 6.2),
    ("h2", "Data Flow Diagrams"),
    ("p", DIAGRAMS[2][3]),
    ("f", dg("03_dfd_level0"), "Data flow diagram, level 0", 6.0),
    ("p", DIAGRAMS[3][3]),
    ("f", dg("04_dfd_level1"), "Data flow diagram, level 1", 6.2),
    ("p", DIAGRAMS[4][3]),
    ("f", dg("05_dfd_level2"), "Data flow diagram, level 2", 6.2),
    ("h2", "UML Diagrams"),
    ("p", DIAGRAMS[5][3]),
    ("f", dg("06_uml_class_diagram"), "UML class diagram", 6.2),
    ("p", DIAGRAMS[6][3]),
    ("f", dg("07_sequence_diagram"), "Sequence diagram of booking and live queue", 6.4),
    ("p", DIAGRAMS[7][3]),
    ("f", dg("08_use_case_diagram"), "Use-case diagram", 5.8),
    ("h2", "Database Design"),
    ("p", DIAGRAMS[8][3]),
    ("f", dg("09_er_diagram"), "Entity-relationship diagram", 6.0),
    ("t", "Table bookings (main columns)", ["Column", "Type", "Meaning"], [
        ["hospital_id, patient_id", "FK", "Hospital and (optional) patient account; walk-ins have no account"],
        ["date, requested_date", "YYYY-MM-DD", "Allocated day and the day the patient asked for"],
        ["token, kind, uses_quota", "int, op/emergency, bool", "Token number; emergency walk-in flag; counted against the emergency quota"],
        ["severity, priority", "text, int", "mild..critical; priority 0 critical, 1 severe, 2 moderate/mild"],
        ["symptoms, condition, specialty", "JSON, text, text", "Selected symptom keys, most likely condition, suggested department"],
        ["noshow_prob", "float", "Calibrated probability at booking time"],
        ["status", "text", "waiting, called, done, no_show, referred"],
        ["is_sample", "bool", "True for the clearly marked synthetic sample patients"],
    ], [1.8, 1.4, 3.1]),
    ("h2", "Module Design"),
    ("t", "Backend modules", ["Module", "Responsibility"], [
        ["routes/auth.py", "Register, log in (JWT), current user"],
        ["routes/hospitals.py", "Hospital list and edit, symptom vocabulary, free-text mapping, triage, recommendation"],
        ["routes/bookings.py", "Create booking (allocation + token), my bookings, booking detail"],
        ["routes/console.py", "Hospital queue, call next, done / no-show, emergency walk-in"],
        ["routes/referrals.py", "Targets, create, consent, accept, complete, decline"],
        ["routes/dashboard.py", "District aggregates"],
        ["services/triage.py", "Severity classification and text-to-symptom mapping"],
        ["services/noshow.py", "Calibrated no-show probability"],
        ["services/scheduling.py", "Day statistics, integer programme, token numbering"],
        ["services/recommend.py", "Hospital ranking with explanations"],
        ["services/queue.py", "Ordering, position, wait estimate, WebSocket hub"],
        ["seed.py", "Seeds 60 hospitals, demo users and the sample patients"],
    ], [1.9, 4.4]),
    ("h2", "User Interface Design"),
    ("p", "The interface is organised by role. Patients get a four-step booking wizard (Symptoms, Severity, Hospital, Token), a My tokens list and a token page with the live position; hospital staff get a console with the day's queue, a Limits panel and a Refer dialog; administrators get a dashboard with a load map, a severity mix, a sortable hospital table and a live activity log. A command palette, light and dark themes and responsive layouts support desktop and phone use. Chapter 8 shows the screens with real data."),
]

# ------------------------------------------------------------------ chapter 6 second half: implementation
API_TABLE = ("t", "REST and WebSocket API", ["Method and path", "Role", "Purpose"], [
    ["POST /api/auth/login, /register; GET /api/auth/me", "Any", "Authentication and profile"],
    ["GET /api/hospitals, /hospitals/{id}; PATCH /hospitals/{id}", "Any / own staff", "Network, hospital details, limits and departments"],
    ["GET /api/symptoms, /specialties", "Any", "Symptom vocabulary (131 symptoms) and departments"],
    ["POST /api/triage/map-text; POST /api/triage", "Any", "Free text to symptoms; severity, reasons, advice"],
    ["POST /api/recommend", "Any", "Top hospitals for severity, specialty, location and date"],
    ["POST /api/bookings; GET /api/bookings/mine, /{id}", "Patient / owner", "Allocate and book; list; detail with live position"],
    ["GET /api/console/{hid}; POST /{hid}/call-next, /{hid}/emergency; POST /console/bookings/{id}/status", "Staff of that hospital / admin", "Queue view and queue actions"],
    ["GET /api/referrals, /referrals/targets; POST /referrals, /{id}/consent, /accept, /complete, /decline", "By role", "Referral lifecycle"],
    ["GET /api/dashboard", "Admin", "District aggregates"],
    ["WS /api/ws/hospital/{hid}", "Any connected client", "queue_changed push (hospital 0 = district dashboard)"],
    ["GET /api/health", "Any", "Liveness"],
], [3.2, 1.3, 1.8])

IMPL6 = [
    ("h2", "Application Architecture"),
    ("p", "The backend is organised as thin routes over service functions. A route validates input with Pydantic, checks the caller's role, calls the services and notifies the WebSocket hub. Every booking runs the same function, create_booking: classify the symptoms, predict the no-show probability, call allocate, insert the booking with the next token number and return the allocation reason so the patient sees why a day was chosen."),
    ("h2", "API Design"),
    ("p", "The API is resource-oriented and JSON-only. Table 'REST and WebSocket API' lists the endpoints. Validation errors return HTTP 422 with a message, role violations 403, missing resources 404 and state conflicts (for example marking an already completed booking) 409."),
    API_TABLE,
    ("h2", "Key Code Walkthroughs"),
    ("h3", "Severity: the maximum of three signals"),
    ("code", """score = sum(weights.get(s, 3) for s in syms)
score_level = next(level for cut, level in SCORE_BANDS if score >= cut)
level = score_level
if best["probability"] >= 0.5:                     # confident condition -> its baseline acuity
    base = acuity.get(best["raw"], "moderate")
    if LEVELS.index(base) > LEVELS.index(level):
        level = base
for s, lv in RED_FLAG_SINGLE.items():              # red flags can only raise the level
    if s in sset and LEVELS.index(lv) > LEVELS.index(level):
        level = lv"""),
    ("p", "Because each stage can only raise the level, adding a rule can make the system more cautious but never less. This is the design choice behind the observed over-triage of mild cases and the 100% red-flag recall."),
    ("h3", "Allocation: the integer programme"),
    ("code", """prob = pulp.LpProblem("day_allocation", pulp.LpMinimize)
x = [pulp.LpVariable(f"x_{i}", cat="Binary") for i in range(len(days))]
w = URGENCY_WEIGHT.get(severity, 6)
prob += pulp.lpSum(x[i] * (w * i + OVERBOOK_PENALTY * max(0, s["booked"] + 1 - h.op_limit))
                   for i, s in enumerate(stats))
prob += pulp.lpSum(x) == 1
for i, s in enumerate(stats):
    prob += x[i] * (s["expected"] + 1 - p_new) <= h.op_limit
    prob += x[i] * (s["booked"] + 1) <= hard_cap(h)
prob.solve(pulp.PULP_CBC_CMD(msg=0))"""),
    ("p", "The infeasible-everywhere case is detected before the solver is called so that the patient receives a clear 'fully booked for the next 7 days' message rather than a solver error."),
    ("h3", "Queue: position and expected wait"),
    ("code", """queue = ordered_waiting(db, b.hospital_id, b.date)       # sorted by (priority, token)
pos = next(i for i, q in enumerate(queue) if q.id == b.id)
m = consult_minutes(db, h, b.date)                        # blends the last 10 real consultations
wait = sum((1 - q.noshow_prob) * m for q in queue[:pos])"""),
    ("h3", "Live update: WebSocket fan-out"),
    ("p", "Every mutating route ends with await hub.notify(hospital_id). The hub sends a small queue_changed message to every client connected to that hospital's channel and to channel 0 (the district dashboard); clients refetch the data they display. Dead sockets are removed on the next send. Sending only a notification, not the data, keeps the push cheap and avoids stale or inconsistent payloads."),
    ("h2", "Security and Error Handling"),
    ("b", ["**Authentication:** bcrypt password hashes and JWT bearer tokens valid for 24 hours; the secret comes from the environment (the development default is flagged in the code).",
           "**Authorisation:** role checks per route; staff can act only on their own hospital; patients can read only their own bookings; the referral summary is hidden from the receiving hospital until consent, verified by the smoke test.",
           "**Input validation:** Pydantic constraints (age 0-120, gender M or F, date within 30 days, text length 2-1000, latitude and longitude ranges).",
           "**Failure handling:** Gemini errors (busy, rate-limited, retired model) fall through to backup models and then to the keyword matcher; the API returns structured messages that the interface shows with a retry action.",
           "**Safety:** a clinical disclaimer is attached to every triage and referral result."]),
    ("h2", "Installation and Execution"),
    ("p", "Run setup.bat once (virtual environment, Python and npm packages, .env) and run.bat to start the API on port 8215 and the web application on port 5215; run_phone.bat adds a Cloudflare quick tunnel for an HTTPS link on a phone. On first start the database is created and seeded with 60 hospitals, demo users and clearly marked sample patients. Demo logins use password demo1234 (patient@mediqueue.app, desk1@mediqueue.app ... desk60@mediqueue.app, admin@mediqueue.app). Appendix B gives the full guide."),
    ("h2", "Implementation Decisions and Their Reasoning"),
    ("t", "Key implementation decisions", ["Decision", "Reason"], [
        ["SQLite instead of a server database", "Zero set-up for a prototype; one file; SQLAlchemy keeps a later move to PostgreSQL open"],
        ["Maximum of three severity signals", "A weak signal must never hide an urgent case; every reason is shown to the user"],
        ["Online ILP per booking (7 variables)", "Instant response and simple constraints; accepts that the result is not a global batch optimum"],
        ["Isotonic calibration of the no-show model", "Expected attendance is a sum of probabilities, so miscalibration would bias overbooking"],
        ["Notify-then-refetch WebSocket protocol", "Consistent data and trivial server code; avoids sending partial state"],
        ["Seeded sample patients flagged is_sample", "Dashboards need realistic load, but synthetic data must never be mistaken for real patients"],
        ["Free-text mapping to a fixed vocabulary", "Gemini output is accepted only if it matches an exact vocabulary key, which prevents invented symptoms"],
    ], [2.4, 3.9]),
]

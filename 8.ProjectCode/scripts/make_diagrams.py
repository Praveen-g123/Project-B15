"""Generate the MediQueue design diagrams (PNG, 150 dpi) into docs/diagrams/ with matplotlib only."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, Circle, Polygon

OUT = Path(__file__).resolve().parents[1] / "docs" / "diagrams"
OUT.mkdir(parents=True, exist_ok=True)

C = {"ui": "#dbeafe", "api": "#dcfce7", "svc": "#fef9c3", "db": "#fde4cf", "ml": "#ede9fe", "ext": "#e5e7eb",
     "ink": "#1f2937", "line": "#374151", "alert": "#fee2e2"}


def canvas(w=11, h=6.6, title=None):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 100); ax.set_ylim(0, 60); ax.axis("off")
    if title:
        ax.text(50, 58, title, ha="center", va="center", fontsize=13, fontweight="bold", color=C["ink"])
    return fig, ax


def box(ax, x, y, w, h, text, fc="#ffffff", fs=9.5, bold=False, ec=None, style="round,pad=0.25,rounding_size=1.0", ls="-"):
    p = FancyBboxPatch((x, y), w, h, boxstyle=style, fc=fc, ec=ec or C["line"], lw=1.2, ls=ls)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=C["ink"],
            fontweight="bold" if bold else "normal", linespacing=1.25)


def arrow(ax, p1, p2, label=None, fs=8, off=(0, 1.2), style="-|>", ls="-", rad=0.0, color=None):
    ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(arrowstyle=style, lw=1.2, color=color or C["line"],
                                                      ls=ls, connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))
    if label:
        ax.text((p1[0] + p2[0]) / 2 + off[0], (p1[1] + p2[1]) / 2 + off[1], label, ha="center", va="center", fontsize=fs,
                color=C["ink"], bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.9))


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name)


def diamond(ax, cx, cy, w, h, text, fc="#fff7ed", fs=8.5):
    ax.add_patch(Polygon([(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)], closed=True,
                         fc=fc, ec=C["line"], lw=1.2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=C["ink"], linespacing=1.2)


# 1 ---------------------------------------------------------------- system architecture
def system_architecture():
    fig, ax = canvas(11, 7, "MediQueue - System Architecture")
    box(ax, 3, 46, 94, 8, "", fc="#f8fafc", ls="--")
    ax.text(5, 52, "Presentation tier - React 19 + Vite 7 + Tailwind 4 (port 5215)", fontsize=9, fontweight="bold")
    for i, t in enumerate(["Landing /\nLogin", "Book a visit\n(4-step wizard)", "My tokens /\nToken detail", "Hospital\nconsole",
                           "Referrals", "District\ndashboard"]):
        box(ax, 5 + i * 15.3, 47, 13.5, 4.2, t, fc=C["ui"], fs=8)
    box(ax, 3, 20, 94, 22, "", fc="#f8fafc", ls="--")
    ax.text(5, 40, "Application tier - FastAPI (port 8215): REST /api + WebSocket /api/ws", fontsize=9, fontweight="bold")
    for i, t in enumerate(["auth", "hospitals\n(+triage, recommend)", "bookings", "console", "referrals", "dashboard"]):
        box(ax, 5 + i * 15.3, 33, 13.5, 4.5, t, fc=C["api"], fs=8)
    for i, t in enumerate(["triage.py\nsymptom model +\nweights + red flags", "noshow.py\ncalibrated\nno-show prob.", "scheduling.py\nPuLP/CBC day\nallocation",
                           "recommend.py\nhospital ranking", "queue.py\norder, position,\nwait + WS hub"]):
        box(ax, 5 + i * 18.3, 22, 16.5, 8, t, fc=C["svc"], fs=8)
    box(ax, 3, 3, 40, 13, "", fc="#f8fafc", ls="--")
    ax.text(5, 14, "Data tier", fontsize=9, fontweight="bold")
    box(ax, 5, 5, 17, 6.5, "SQLite app.db\nhospitals, users,\nbookings, referrals", fc=C["db"], fs=8)
    box(ax, 24, 5, 17, 6.5, "models/*.joblib\ntriage + no-show\nmodels", fc=C["ml"], fs=8)
    box(ax, 47, 3, 50, 13, "", fc="#f8fafc", ls="--")
    ax.text(49, 14, "External services", fontsize=9, fontweight="bold")
    box(ax, 49, 5, 14, 6.5, "Gemini API\n(optional text\n-> symptoms)", fc=C["ext"], fs=8)
    box(ax, 65, 5, 14, 6.5, "OpenStreetMap\ntiles + hospital\nlocations", fc=C["ext"], fs=8)
    box(ax, 81, 5, 14, 6.5, "Cloudflare quick\ntunnel (HTTPS\nphone access)", fc=C["ext"], fs=8)
    arrow(ax, (50, 46), (50, 43), "HTTPS / JSON + WS", fs=8, off=(10, 0), style="<|-|>")
    arrow(ax, (13.5, 11.5), (13.5, 22), style="<|-|>")
    arrow(ax, (32.5, 11.5), (32.5, 22), style="<|-|>")
    arrow(ax, (56, 11.5), (22, 22), "optional", fs=7.5, off=(2, 3.2), style="<|-")
    save(fig, "01_system_architecture")


# 2 ---------------------------------------------------------------- high-level workflow
def high_level_workflow():
    fig, ax = canvas(11, 5.6, "MediQueue - High-Level Workflow")
    steps = [("1. Describe\nsymptoms\n(pick or free text)", C["ui"]), ("2. Severity\nmild / moderate /\nsevere / critical", C["ml"]),
             ("3. Recommend\n3 hospitals\n(severity, distance,\nspecialty, slots)", C["svc"]), ("4. Allocate day\nILP with no-show\naware overbooking", C["svc"]),
             ("5. Token issued\nlive position +\nwait over WebSocket", C["api"])]
    for i, (t, c) in enumerate(steps):
        x = 2 + i * 19.6
        box(ax, x, 33, 16.5, 14, t, fc=c, fs=9)
        if i < 4:
            arrow(ax, (x + 16.5, 40), (x + 19.6, 40))
    box(ax, 2, 12, 22, 12, "Hospital desk\ncall next, done,\nno-show, emergency", fc=C["ui"], fs=9)
    box(ax, 30, 12, 22, 12, "Referral\nconsent -> accept ->\ncomplete", fc=C["api"], fs=9)
    box(ax, 58, 12, 22, 12, "District dashboard\nload, waits,\nseverity mix", fc=C["db"], fs=9)
    box(ax, 84, 12, 14, 12, "Queue\nre-estimated", fc=C["alert"], fs=9)
    arrow(ax, (87, 33), (87, 24), "token", off=(5, 0))
    arrow(ax, (24, 18), (30, 18), style="<|-|>"); arrow(ax, (52, 18), (58, 18), style="-|>"); arrow(ax, (80, 18), (84, 18), style="<|-")
    arrow(ax, (13, 24), (13, 33), "queue events", off=(-0.5, -0.4), style="<|-")
    ax.text(50, 4, "Critical cases: emergency advice (call 108), only emergency-capable hospitals, same-day emergency quota.",
            ha="center", fontsize=9, style="italic")
    save(fig, "02_high_level_workflow")


# 3 ---------------------------------------------------------------- DFD level 0
import math


def biarrow(ax, p1, p2, l1, l2, gap=1.3, fs=7.6):
    """Two parallel arrows between p1 and p2 (p1->p2 labelled l1, p2->p1 labelled l2)."""
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    n = math.hypot(dx, dy)
    nx, ny = -dy / n * gap, dx / n * gap
    a1, b1 = (p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny)
    a2, b2 = (p2[0] - nx, p2[1] - ny), (p1[0] - nx, p1[1] - ny)
    arrow(ax, a1, b1); arrow(ax, a2, b2)
    ax.text((a1[0] + b1[0]) / 2 + nx * 2.6, (a1[1] + b1[1]) / 2 + ny * 2.6, l1, ha="center", va="center", fontsize=fs)
    ax.text((a2[0] + b2[0]) / 2 - nx * 2.6, (a2[1] + b2[1]) / 2 - ny * 2.6, l2, ha="center", va="center", fontsize=fs)


def dfd0():
    fig, ax = canvas(11.5, 6.6, "Data Flow Diagram - Level 0 (Context)")
    cx, cy, r = 50, 29, 10
    ax.add_patch(Circle((cx, cy), r, fc=C["svc"], ec=C["line"], lw=1.5))
    ax.text(cx, cy, "0\nMediQueue\nOP booking\nsystem", ha="center", va="center", fontsize=10, fontweight="bold")
    for t, (x, y) in {"Patient": (2, 44), "OP desk\n/ doctor": (2, 10), "District\nadministrator": (80, 44), "Receiving\nhospital": (80, 10)}.items():
        box(ax, x, y, 18, 7, t, fc=C["ui"], fs=9.5, style="square,pad=0.2")
    biarrow(ax, (20, 46), (41.5, 34.5), "symptoms, booking\nrequest, consent", "severity, hospitals,\ntoken, live wait", gap=1.4)
    biarrow(ax, (20, 12), (41.5, 24), "call next, status,\nemergency, limits", "queue, load,\nreferral inbox", gap=1.4)
    biarrow(ax, (80, 46), (58.5, 34.5), "dashboard request", "district load,\nwaits, severity mix", gap=1.4)
    biarrow(ax, (80, 12), (58.5, 24), "accept, complete", "referral summary\n(after consent)", gap=1.4)
    box(ax, 38, 2, 24, 6, "Gemini API (optional)", fc=C["ext"], fs=9, style="square,pad=0.2")
    biarrow(ax, (47, 8.6), (47, 19), "free text", "symptom keys", gap=1.2)
    save(fig, "03_dfd_level0")


# 4 ---------------------------------------------------------------- DFD level 1
def dfd1():
    fig, ax = canvas(11.5, 7.4, "Data Flow Diagram - Level 1")
    P = {"1": (14, 44, "1.0\nTriage\n(severity)"), "2": (38, 44, "2.0\nRecommend\nhospitals"), "3": (62, 44, "3.0\nAllocate day\n& issue token"),
         "4": (86, 44, "4.0\nLive queue\n& wait"), "5": (62, 10, "5.0\nReferral\nmanagement"), "6": (38, 10, "6.0\nConsole &\ndashboard")}
    for x, y, t in P.values():
        ax.add_patch(Ellipse((x, y), 18, 11, fc=C["svc"], ec=C["line"], lw=1.3))
        ax.text(x, y, t, ha="center", va="center", fontsize=9, fontweight="bold")
    stores = {"D4": (3, "D4  ML models"), "D1": (27, "D1  hospitals, users"), "D2": (51, "D2  bookings"), "D3": (75, "D3  referrals")}
    for k, (x, t) in stores.items():
        ax.plot([x, x + 21], [28.5, 28.5], color=C["line"], lw=1.4); ax.plot([x, x + 21], [24.5, 24.5], color=C["line"], lw=1.4)
        ax.text(x + 10.5, 26.5, t, ha="center", va="center", fontsize=8.6)
    box(ax, 1, 53, 12, 5, "Patient", fc=C["ui"], style="square,pad=0.2")
    box(ax, 1, 9, 12, 7, "OP desk /\nadmin", fc=C["ui"], style="square,pad=0.2")
    box(ax, 86, 2, 12, 7, "Receiving\nhospital", fc=C["ui"], style="square,pad=0.2")
    arrow(ax, (7, 53), (11, 49.5), "symptoms", off=(-3.8, 0.5))
    arrow(ax, (23, 44), (29, 44), "severity,\nspecialty", off=(0, 4.3))
    arrow(ax, (47, 44), (53, 44), "chosen\nhospital", off=(0, 4.3))
    arrow(ax, (71, 44), (77, 44), "token,\nstatus", off=(0, 4.3))
    arrow(ax, (14, 28.5), (14, 38.5))
    arrow(ax, (38, 28.5), (38, 38.5))
    arrow(ax, (58, 38.5), (58, 28.5), "insert", off=(-3.5, 0), style="<|-|>")
    arrow(ax, (72, 28.5), (82, 38.5), "queue", off=(5.5, -0.5))
    arrow(ax, (13, 13.5), (29, 11), "calls, limits,\nemergency", off=(0, 4.2))
    arrow(ax, (47, 10), (53, 10), "referral\nstatus", off=(0, 4.2), style="<|-")
    arrow(ax, (38, 15.5), (50, 24.5), "read", off=(-4.3, 0))
    arrow(ax, (62, 15.5), (82, 24.5), "create / update", off=(3.5, 4.5), style="<|-|>")
    arrow(ax, (86, 6), (71, 9), "accept,\ncomplete", off=(0, 3.8))
    save(fig, "04_dfd_level1")


# 5 ---------------------------------------------------------------- DFD level 2 (process 3.0)
def dfd2():
    fig, ax = canvas(11.5, 6.6, "Data Flow Diagram - Level 2 (Process 3.0 Allocate day and issue token)")
    items = [(14, 40, "3.1\nPredict\nno-show p"), (38, 40, "3.2\nRead day stats\n(n_d, E_d)"), (62, 40, "3.3\nSolve ILP\n(PuLP / CBC)"),
             (86, 40, "3.4\nEmergency\nquota check"), (62, 14, "3.5\nIssue token,\nstore booking"), (30, 14, "3.6\nNotify queue\n(WebSocket)")]
    for x, y, t in items:
        ax.add_patch(Ellipse((x, y), 17, 12, fc=C["svc"], ec=C["line"], lw=1.3))
        ax.text(x, y, t, ha="center", va="center", fontsize=8.8, fontweight="bold")
    box(ax, 2, 52, 20, 5, "Triage result +\nbooking request", fc=C["ui"], fs=8.5, style="square,pad=0.2")
    arrow(ax, (12, 52), (14, 46.5))
    arrow(ax, (22.5, 40), (29.5, 40), "p", off=(0, 2))
    arrow(ax, (46.5, 40), (53.5, 40), "n_d, E_d", off=(0, 2.5))
    arrow(ax, (77.5, 40), (70.5, 40), None)
    ax.text(74, 43.6, "critical &\nsame day?", fontsize=7.5, ha="center")
    arrow(ax, (62, 34), (62, 20), "day + flag", off=(6, 0))
    arrow(ax, (86, 34), (70, 18), "quota slot", off=(8, 0))
    arrow(ax, (52, 14), (40, 14), "queue_changed", off=(0, 2.5))
    for x, y, w, t in [(8, 22, 24, "D4 no-show model"), (36, 26, 26, "D2 bookings"), (70, 3, 26, "D2 bookings (new row)")]:
        ax.plot([x, x + w], [y + 3.5, y + 3.5], color=C["line"], lw=1.3); ax.plot([x, x + w], [y, y], color=C["line"], lw=1.3)
        ax.text(x + w / 2, y + 1.75, t, ha="center", va="center", fontsize=8.5)
    arrow(ax, (20, 25.5), (14, 34), None, style="-|>")
    arrow(ax, (45, 29.5), (38, 34), None, style="<|-|>")
    arrow(ax, (62, 8), (72, 5.5), None)
    save(fig, "05_dfd_level2")


# 6 ---------------------------------------------------------------- UML class
def uml_class():
    fig, ax = canvas(11.5, 7.8, "UML Class Diagram (data model and services)")

    def cls(x, y, w, name, attrs, ops=None, fc="#ffffff"):
        h = 3.0 + 1.9 * (len(attrs) + (len(ops) if ops else 0)) + (1 if ops else 0)
        ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle="square,pad=0", fc=fc, ec=C["line"], lw=1.3))
        ax.add_patch(FancyBboxPatch((x, y - 3), w, 3, boxstyle="square,pad=0", fc="#e0e7ff", ec=C["line"], lw=1.3))
        ax.text(x + w / 2, y - 1.5, name, ha="center", va="center", fontsize=9, fontweight="bold")
        yy = y - 4.4
        for a in attrs:
            ax.text(x + 0.8, yy, a, fontsize=7.4, va="center", family="monospace"); yy -= 1.9
        if ops:
            ax.plot([x, x + w], [yy + 1.3, yy + 1.3], color=C["line"], lw=1)
            yy -= 0.6
            for o in ops:
                ax.text(x + 0.8, yy, o, fontsize=7.4, va="center", family="monospace"); yy -= 1.9
    cls(2, 57, 24, "Hospital", ["id, osm_id, name", "lat, lon, address", "specialties : csv", "has_emergency : bool", "op_limit, emergency_quota",
                                "avg_consult_min, op_start"], ["specialty_list()"], C["db"])
    cls(34, 57, 24, "User", ["id, name, email", "password_hash", "role : patient|staff|admin", "hospital_id -> Hospital", "age, gender, phone"], None, C["db"])
    cls(66, 57, 31, "Booking", ["id, hospital_id, patient_id", "date, requested_date, token", "kind : op|emergency", "uses_quota : bool", "severity, priority",
                                "symptoms (JSON), condition", "specialty, noshow_prob", "status : waiting|called|done|", "         no_show|referred", "created_at, called_at, completed_at"], None, C["db"])
    cls(66, 31, 31, "Referral", ["id, booking_id, patient_id", "from_hospital_id, to_hospital_id", "specialty, reason, summary(JSON)", "consent, consent_at",
                                 "status : pending_consent|sent|", "         accepted|completed|declined", "new_booking_id, created_by"], None, C["db"])
    cls(2, 34, 28, "TriageService", ["model, vocab, weights", "acuity, specialty_map"], ["classify(symptoms)", "keyword_map(text)", "gemini_map(text)"], C["svc"])
    cls(34, 34, 28, "SchedulingService", ["URGENCY_WEIGHT", "MAX_OVERBOOK = 0.15"], ["day_stats(h, day)", "allocate(h, day, p, sev)", "next_token(h, day)"], C["svc"])
    cls(2, 18, 28, "RecommendService", ["WEIGHTS per severity"], ["recommend(lat, lon, sev,", "          specialty, day)"], C["svc"])
    cls(34, 18, 28, "QueueService / QueueHub", ["clients : {hospital: ws}"], ["ordered_waiting()", "booking_status(b)", "notify(hospital)"], C["svc"])
    arrow(ax, (26, 50), (34, 50), "staff of", off=(0, 1.4), style="-")
    arrow(ax, (26, 42), (66, 42), "Hospital 1 ... * Booking", off=(0, 1.5), style="-")
    arrow(ax, (58, 52), (66, 52), "1 ... *", off=(0, 1.6), style="-")
    arrow(ax, (81.5, 35), (81.5, 31), "1 ... 0..1", off=(6, 0), style="-")
    arrow(ax, (62, 28), (66, 26), "writes", fs=7, off=(0, -1.8), style="-|>", ls="--")
    arrow(ax, (62, 14), (66, 25), "orders", fs=7, off=(-1, -1.2), style="-|>", ls="--")
    save(fig, "06_uml_class_diagram")


# 7 ---------------------------------------------------------------- sequence diagram
def sequence():
    fig, ax = canvas(12, 8, "Sequence Diagram - Patient Books a Visit and Watches the Live Queue")
    names = ["Patient\n(React)", "FastAPI\nroutes", "Triage\nservice", "Recommend\nservice", "Scheduling\nservice", "SQLite", "Queue hub\n(WebSocket)"]
    xs = [7, 22, 36, 50, 64, 78, 92]
    for x, n in zip(xs, names):
        box(ax, x - 6, 51, 12, 5.2, n, fc=C["ui"], fs=8.5)
        ax.plot([x, x], [51, 3], color="#9ca3af", lw=1, ls="--")
    msgs = [(0, 1, 48.5, "POST /api/triage {symptoms}"), (1, 2, 46, "classify(symptoms)"), (2, 1, 43.8, "severity, top-3 conditions, specialty", True),
            (1, 0, 41.6, "severity + advice + disclaimer", True), (0, 1, 39.2, "POST /api/recommend {lat, lon, date}"),
            (1, 3, 37, "recommend(...)"), (3, 5, 34.9, "day_stats per hospital"), (3, 1, 32.8, "ranked top 3", True),
            (0, 1, 30.4, "POST /api/bookings {hospital, date, symptoms}"), (1, 4, 28.2, "allocate(h, date, p_noshow, severity)"),
            (4, 5, 26, "read n_d, E_d for 7 days"), (4, 4, 23.9, "solve ILP (CBC)"), (4, 1, 21.8, "day, uses_quota, moved", True),
            (1, 5, 19.6, "INSERT booking (token, status = waiting)"), (1, 6, 17.4, "notify(hospital_id)"),
            (6, 0, 15.2, "queue_changed (WebSocket)", True), (0, 1, 13, "GET /api/bookings/{id}"), (1, 0, 10.8, "position, wait_min, ETA", True)]
    for m in msgs:
        a, b, y, t = m[:4]
        dashed = len(m) > 4
        if a == b:
            ax.annotate("", xy=(xs[a] + 0.2, y - 1.3), xytext=(xs[a] + 0.2, y), arrowprops=dict(arrowstyle="-|>", color=C["line"], connectionstyle="arc3,rad=-1.4"))
            ax.text(xs[a] + 2.2, y - 0.6, t, fontsize=8, va="center")
            continue
        ax.annotate("", xy=(xs[b], y), xytext=(xs[a], y), arrowprops=dict(arrowstyle="-|>", lw=1.2, color=C["line"], ls="--" if dashed else "-"))
        ax.text((xs[a] + xs[b]) / 2, y + 0.9, t, ha="center", fontsize=7.8, bbox=dict(fc="white", ec="none", pad=0.3))
    ax.text(50, 6, "Desk 'Call next' later triggers the same notify -> queue_changed -> refetch loop, so every waiting patient sees a new position.",
            ha="center", fontsize=8.5, style="italic")
    save(fig, "07_sequence_diagram")


# 8 ---------------------------------------------------------------- use case
def use_case():
    fig, ax = canvas(11, 7.2, "Use-Case Diagram")
    ax.add_patch(FancyBboxPatch((28, 5), 44, 51, boxstyle="round,pad=0.3", fc="#f8fafc", ec=C["line"], lw=1.3, ls="--"))
    ax.text(50, 53.4, "MediQueue", ha="center", fontsize=10, fontweight="bold")
    ucs = {"p": ["Register / log in", "Describe symptoms", "View severity & advice", "Get hospital suggestions", "Book token", "Watch live position / wait", "Give referral consent"],
           "s": ["Run today's queue (call next)", "Mark done / no-show", "Insert emergency", "Set OP limits & departments", "Create referral"],
           "a": ["View district dashboard", "Monitor referrals"]}
    pos = {}
    y = 49.5
    for k in ["p", "s", "a"]:
        for t in ucs[k]:
            ax.add_patch(Ellipse((50, y), 30, 2.5, fc=C["svc"], ec=C["line"])); ax.text(50, y, t, ha="center", va="center", fontsize=7.6)
            pos[t] = y; y -= 3.0

    def actor(x, y, name):
        ax.add_patch(Circle((x, y + 4), 1.1, fc="white", ec=C["line"], lw=1.3))
        ax.plot([x, x], [y + 2.9, y], color=C["line"]); ax.plot([x - 2, x + 2], [y + 2, y + 2], color=C["line"])
        ax.plot([x, x - 1.6], [y, y - 2.6], color=C["line"]); ax.plot([x, x + 1.6], [y, y - 2.6], color=C["line"])
        ax.text(x, y - 4.4, name, ha="center", fontsize=8.6, fontweight="bold")
    actor(10, 42, "Patient"); actor(10, 18, "Hospital OP desk\n/ doctor"); actor(90, 42, "District admin"); actor(90, 18, "Receiving\nhospital")
    for t in ucs["p"]:
        ax.plot([12, 35], [44, pos[t]], color="#6b7280", lw=0.7)
    for t in ucs["s"]:
        ax.plot([12, 35], [20, pos[t]], color="#6b7280", lw=0.7)
    for t in ucs["a"]:
        ax.plot([88, 65], [44, pos[t]], color="#6b7280", lw=0.7)
    for t in ["Create referral", "Give referral consent"]:
        ax.plot([88, 65], [20, pos[t]], color="#6b7280", lw=0.7)
    ax.text(50, 1.5, "Receiving hospital accepts and completes referrals; the admin may also use the console and referral screens.", ha="center", fontsize=8, style="italic")
    save(fig, "08_use_case_diagram")


# 9 ---------------------------------------------------------------- ER diagram
def er():
    fig, ax = canvas(11, 7, "Entity-Relationship Diagram (SQLite schema)")

    def ent(x, y, w, name, cols):
        h = 3.2 + 2.0 * len(cols)
        ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle="square,pad=0", fc="#fff", ec=C["line"], lw=1.4))
        ax.add_patch(FancyBboxPatch((x, y - 3.2), w, 3.2, boxstyle="square,pad=0", fc="#fde4cf", ec=C["line"], lw=1.4))
        ax.text(x + w / 2, y - 1.6, name, ha="center", va="center", fontsize=10, fontweight="bold")
        yy = y - 4.6
        for c in cols:
            ax.text(x + 0.8, yy, c, fontsize=7.5, va="center", family="monospace"); yy -= 2.0
    ent(2, 56, 26, "hospitals", ["PK id", "osm_id", "name, address", "lat, lon", "ownership", "specialties (csv)", "has_emergency", "op_limit", "emergency_quota", "avg_consult_min", "op_start"])
    ent(37, 56, 26, "users", ["PK id", "name", "email (unique)", "password_hash", "role", "FK hospital_id", "age, gender, phone"])
    ent(70, 56, 29, "bookings", ["PK id", "FK hospital_id", "FK patient_id", "patient_name, age, gender", "date, requested_date", "token, kind, uses_quota", "severity, priority", "symptoms (JSON)",
                                  "condition, specialty", "noshow_prob, status", "referral_id, is_sample", "created/called/completed_at"])
    ent(37, 32, 29, "referrals", ["PK id", "FK booking_id", "FK patient_id", "FK from_hospital_id", "FK to_hospital_id", "specialty, reason", "summary (JSON)", "consent, consent_at", "status",
                                   "new_booking_id", "FK created_by"])
    arrow(ax, (28, 51.5), (37, 51.5), "1 : N (staff)", off=(0, 1.8), style="-")
    arrow(ax, (63, 51.5), (70, 51.5), "1 : N", off=(0, 1.8), style="-")
    arrow(ax, (28, 35), (70, 35), "hospitals 1 : N bookings", off=(0, 1.5), style="-")
    arrow(ax, (66, 30), (70, 30), None, style="-")
    ax.text(68, 25.5, "bookings 1 : 0..1\nreferrals", fontsize=7.6, ha="center")
    arrow(ax, (37, 22), (16, 30.5), "from / to hospital", off=(-1, -2.2), style="-", ls=":")
    ax.text(50, 1.5, "Tables are created by SQLAlchemy metadata on first start; sample patients are flagged with bookings.is_sample.", ha="center", fontsize=8.5, style="italic")
    save(fig, "09_er_diagram")


# 10 --------------------------------------------------------------- allocation flowchart
def flow_allocation():
    fig, ax = canvas(10, 8.4, "Core Algorithm - Day Allocation with No-Show-Aware Overbooking")
    box(ax, 28, 52, 44, 5, "Start: booking request (hospital h, requested day d0,\nseverity s, no-show probability p)", fc=C["ui"], fs=8)
    diamond(ax, 50, 44.5, 40, 8, "s = critical AND d0 = today\nAND quota_used < emergency_quota ?", fs=8)
    box(ax, 76, 41.5, 23, 6, "Use emergency-quota slot\n(same day, token issued)", fc=C["alert"], fs=8)
    box(ax, 22, 33.5, 56, 5, "For d in d0 ... d0+6:  n_d = bookings,  E_d = sum(1 - p_i)", fc=C["svc"], fs=8)
    box(ax, 12, 25, 76, 6, "feasible_d :  E_d + (1 - p) <= op_limit\nAND  n_d + 1 <= floor(1.15 * op_limit)", fc=C["svc"], fs=8)
    diamond(ax, 50, 18.5, 30, 6.4, "any feasible day ?", fs=8.5)
    box(ax, 76, 15.5, 23, 6, "Reject: fully booked\nfor the next 7 days", fc=C["alert"], fs=8)
    box(ax, 8, 6, 84, 7.5, "minimise  sum_d x_d * ( w_s * (d - d0) + 5 * max(0, n_d + 1 - op_limit) )\ns.t.  sum_d x_d = 1,  x_d in {0,1},  per-day feasibility constraints\n"
        "w_s : critical 100, severe 20, moderate 6, mild 3  -  solved by PuLP / CBC", fc=C["ml"], fs=8)
    box(ax, 33, 0, 34, 3.6, "Chosen day -> token -> notify queue", fc=C["api"], fs=8)
    arrow(ax, (50, 52), (50, 48.5))
    arrow(ax, (70, 44.5), (76, 44.5), "yes", off=(0, 1.6)); arrow(ax, (50, 40.5), (50, 38.6), "no", off=(2, 0))
    arrow(ax, (50, 33.5), (50, 31)); arrow(ax, (50, 25), (50, 21.7))
    arrow(ax, (65, 18.5), (76, 18.5), "no", off=(0, 1.6)); arrow(ax, (50, 15.3), (50, 13.5), "yes", off=(2, 0))
    arrow(ax, (50, 6), (50, 3.6))
    save(fig, "10_flowchart_allocation")


# 11 --------------------------------------------------------------- severity flowchart
def flow_severity():
    fig, ax = canvas(10, 7.4, "Severity Classification Logic")
    box(ax, 33, 51, 34, 5, "Selected symptoms (multi-hot vector)", fc=C["ui"], fs=9)
    box(ax, 3, 38, 28, 8, "Symptom-weight score\nsum of weights (1-7)\n<8 mild | 8-14 moderate\n15-23 severe | >=24 critical", fc=C["svc"], fs=8.3)
    box(ax, 36, 38, 28, 8, "Logistic regression\ntop-3 conditions\nif p(top-1) >= 0.5 ->\ncondition baseline acuity", fc=C["ml"], fs=8.3)
    box(ax, 69, 38, 28, 8, "Red-flag rules\ncoma, confusion, one-sided\nweakness, chest pain +\nbreathlessness ...", fc=C["alert"], fs=8.3)
    box(ax, 28, 23, 44, 7, "severity = max(score band, condition acuity, red flags)\nmild < moderate < severe < critical", fc="#ffffff", fs=9, bold=True)
    box(ax, 3, 6, 28, 8, "Department:\ncondition -> specialist table\n(p >= 0.3, else General Medicine)", fc=C["svc"], fs=8.3)
    box(ax, 36, 6, 28, 8, "Priority: critical 0, severe 1,\nmoderate / mild 2\n(token order inside group)", fc=C["api"], fs=8.3)
    box(ax, 69, 6, 28, 8, "Critical: emergency advice,\nemergency-capable hospitals,\nemergency quota", fc=C["alert"], fs=8.3)
    for x in (17, 50, 83):
        arrow(ax, (50, 51), (x, 46.2)); arrow(ax, (x, 38), (50, 30.2))
    for x in (17, 50, 83):
        arrow(ax, (50, 23), (x, 14.2))
    save(fig, "11_flowchart_severity")


if __name__ == "__main__":
    for f in (system_architecture, high_level_workflow, dfd0, dfd1, dfd2, uml_class, sequence, use_case, er, flow_allocation, flow_severity):
        f()

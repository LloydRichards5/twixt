"""Check Twixt's data files before you publish, and preview what's coming up.

Run from the project folder:
    python tools/check.py            # check both files
    python tools/check.py --days 7   # also show the next 7 days' questions
    python tools/check.py --fail-if-low   # used by the Monday GitHub check
"""
import json, sys, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPICS = {"Space", "Geography", "Nature", "Science", "Sport", "Culture", "Money", "Food", "Tech", "Body", "History", "Ocean", "Transport", "Music", "Weather", "Words"}
N = 5
problems, notes = [], []

try:
    qfile = json.loads((ROOT / "data/questions.json").read_text(encoding="utf-8"))
    tfile = json.loads((ROOT / "data/quotes.json").read_text(encoding="utf-8"))
except json.JSONDecodeError as e:
    sys.exit(f"JSON error (often a missing or extra comma): {e}")

qs, quotes = qfile["questions"], tfile["quotes"]
start = dt.date.fromisoformat(qfile["start_date"])

seen_ids, seen_text = set(), set()
for i, q in enumerate(qs, 1):
    where = f"question #{i} (id {q.get('id')})"
    for f in ("id", "topic", "question", "answer", "unit", "source"):
        if q.get(f) in (None, ""):
            problems.append(f"{where}: missing '{f}'")
    if q.get("id") in seen_ids:
        problems.append(f"{where}: duplicate id")
    seen_ids.add(q.get("id"))
    if q.get("question") in seen_text:
        problems.append(f"{where}: duplicate question text")
    seen_text.add(q.get("question"))
    if not isinstance(q.get("answer"), (int, float)) or q["answer"] <= 0:
        problems.append(f"{where}: answer must be a positive number (no quotes, commas or units)")
    if q.get("topic") not in TOPICS:
        notes.append(f"{where}: topic '{q.get('topic')}' has no artwork; it will use the default backdrop")
    if q.get("status") == "verify":
        notes.append(f"{where}: still marked 'verify': {q.get('question')}")

pfile = ROOT / "data/practice.json"
if pfile.exists():
    prac = json.loads(pfile.read_text(encoding="utf-8"))["questions"]
    daily_text = {q.get("question") for q in qs}
    for i, q in enumerate(prac, 1):
        if not isinstance(q.get("answer"), (int, float)) or q["answer"] <= 0:
            problems.append(f"practice #{i}: answer must be a positive number")
        if q.get("question") in daily_text:
            problems.append(f"practice #{i}: also in questions.json (practice questions should be separate)")
    print(f"{len(prac)} practice-only questions.")

for i, t in enumerate(quotes, 1):
    if not t.get("text") or not t.get("work"):
        problems.append(f"quote #{i}: needs 'text' and 'work'")

today = dt.date.today()
day_no = max(1, (today - start).days + 1)
days_total = len(qs) // N
left = days_total - day_no
print(f"{len(qs)} questions ({days_total} days), {len(quotes)} quotes. Day 1 = {start}. Today is day {day_no}.")
if left < 14:
    print(f"⚠  Only {max(left, 0)} days of new questions left: after that the game repeats from the start.")
else:
    print(f"New questions until {today + dt.timedelta(days=left)} ({left} days).")
if len(qs) % N:
    notes.append(f"{len(qs) % N} question(s) beyond a full day: add {N - len(qs) % N} more to fill the last day")

if "--fail-if-low" in sys.argv and left < 14:
    print("::error::Twixt is running low on questions: add more to data/questions.json")
    sys.exit(2)

if "--days" in sys.argv:
    n = int(sys.argv[sys.argv.index("--days") + 1])
    for d in range(day_no, day_no + n):
        print(f"\nDay {d}  ({start + dt.timedelta(days=d - 1)})")
        for k in range(N):
            p = (d - 1) * N + k
            if p >= len(qs):
                print("  (bank used up: the game replays past questions in a shuffled order)")
                break
            q = qs[p]
            print(f"  [{q['topic']}] {q['question']}  →  {q['answer']} {q['unit']}")

for n_ in notes:
    print("note:", n_)
if problems:
    print("\n✗ Fix these before publishing:")
    for p in problems:
        print("  -", p)
    sys.exit(1)
print("\n✓ Data files look good.")

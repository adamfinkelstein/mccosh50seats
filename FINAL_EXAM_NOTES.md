# Final exam seating: notes (Dec 2026)

Planning notes for re-seating the COS126 Fall 2026 class for the final exam, starting from the
midterm. **First draft implemented 2026-12-13:** `exam/shuffle_midterm_final.py` with
`exam/final_config.toml`. Run:

```bash
python run_pipeline.py --data data/real --config exam/final_config.toml
```

Outputs go to `output/real-final/`, so the midterm outputs in `output/real/` are left alone. The files to hand out are in `output/real-final/deliverables/`.

**Privacy:** this file is in a public repository. It has counts only, never names or netids; real
lists stay in `data/real/`.

## Rules (from Adam, 2026-12-13)

1. Shuffle seats mostly at random (seeded, like `assign_seats.py`).
2. Every student in `lefty.txt` gets a left-handed desk, and no one else sits at one (same rule as
   the midterm).
3. Leave **ML-12-D** empty: it's the lone left-handed desk in Main Left, beside a pillar.
4. Students who dropped the course get no seat: use the new roster `data/real/enroll2.txt`.
5. **Fairness:** everyone who sat in the balcony (BL/BC/BR) at the midterm sits on the main floor
   at the final.
6. Students on the front lists (`final-front-*.txt`) sit at the front of the main floor, in rows 2–n
   as needed. Row 1 stays reserved. They don't need to be kept apart.
   **Accommodations take priority:** a student on a front list and the accommodations list takes the
   exam in the accommodations room. Repeated names in the front lists are fine.

## Roster changes: enroll1.txt (midterm) → enroll2.txt (final)

* 225 → 216 students: **9 dropped**, none added.
* **1 name change** (first name). Same netid and ID, so only the printed name changes.
* None of the dropped students were on the left-handed or accommodations lists.
* Midterm seats of the dropped students: 1 in ML, 3 in MC, 4 in MR, 1 in BR.
* Same format and CRLF line endings as `enroll1.txt`.
* File names (renamed 2026-12-14): midterm `enroll1.txt` and `accommodations1.txt`; final `enroll2.txt` and `accommodations2.txt`.
* Still 14 left-handed students. 3 of them sat in the balcony, so under rule 5 they need main-floor left-handed desks.
* Accommodations: 3 now, and **one or a couple more** are expected for the final.

## Data we have

* **Actual midterm seats:** `data/real/midterm_roster_seated.csv` (git-ignored; same columns as
  `students_seated.csv`: `netid,last,first,precept,year,Special,Seat`). Checked 2026-12-13:
  - it matches `enroll1.txt` exactly: 225 netids, the same names, precepts and years;
  - Special matches `lefty.txt` (14) and `accommodations1.txt` (3), and the 3 accommodations rows have no seat;
  - all 222 seats exist in `room/seats.csv`, with no duplicates; lefties sat only at left-handed desks and
    no one else did; ML-12-D was empty;
  - every seat matches the handout PDF used at the exam (`../grade-midterm/mccosh50_roster_assignments_final.pdf`).
  
  `output/real/students_seated.csv` is a seed-0 re-run and **not** what students actually sat in.
* At the midterm: ML 61, MC 58, MR 54, BL 13, BC 22, BR 14, plus 3 in JRR-A17.
* Still enrolled: ML 60, MC 55, MR 50, BL 13, BC 22, BR 13, plus 3 in JRR-A17.
* **48** students still enrolled sat in the balcony, and all of them must move to the main floor.

## Capacity (rough, every other seat)

* To seat in the room: 216 − 3 accommodations = **213** (211–212 if 1–2 more accommodations are added).
* Main floor without row 1: about **176** (fewer if MC row 13 stays empty, and minus ML-12-D,
  MC-11-W and MC-12-W). Balcony: about **49**.
* So the balcony is nearly full again: roughly 37+ students who were on the main floor at the
  midterm move up. Rule 5 fits (48 need main-floor seats, and there are ~176).
* Possible tension: left-handed desks are mostly on the main floor (MC/MR column A). The balcony has
  6 (BC-1..3-A, BR-1..3-A). Left-handed students who were in the balcony must take main-floor desks.

## How the draft works

* **Inputs** in `data/real/`:
  - `enroll2.txt`, `lefty.txt` and `accommodations2.txt` (5 students: the midterm's 3 + 2 new);
  - `midterm_roster_seated.csv`;
  - `final-front-af.txt` and `final-front-mh.txt`, each line "netid First Last".
* **Steps 1–2** are `build_students.py` and `plan_seats.py`, run with `--config exam/final_config.toml`.
  The config adds `excluded_seats = ["ML-12-D"]`: the planner drops any every-other pattern that
  uses an excluded seat.
* **Step 3** is `shuffle_midterm_final.py`, a seeded random fill. Groups go in order, most constrained first, into
  nested pools (front rows ⊂ main floor ⊂ room), separately for left-handed desks and other seats:
  1. front-list students go to main rows 2..n, where n is the fewest rows that hold them;
  2. midterm-balcony students go to the main floor;
  3. everyone else goes anywhere left.
  
  Then it checks every rule again and writes `students_seated.csv` and `midterm_vs_final.csv`.
* **Front lists:**
  - A netid that isn't in the roster is replaced by the student whose name matches exactly, with a NOTE.
    Otherwise it stops with an error.
  - Repeated names are ignored.
  - Accommodations students are skipped, with a NOTE (accommodations take priority over front).
* **Steps 4–5** are the usual charts and PDFs. The course line reads "COS126 Final, Fall 2026".

## Current result (seed 0, 2026-12-14, fourth version)

Changes:
* **Early exam:** 2 students take the final early in **CS 301** (`data/real/early.txt`; `[inputs] early`,
  `[exam] early_room`). Their Special is "Early", and the seating chart PDF lists them with "CS 301" and no seat.
  Priority across the lists is early > accommodations > lefty / front. One of the two early students was on the lefty list,
  and both were on the front lists. A shared `other_rooms()` (in `settings.py`) maps Accom → McCosh 60 and Early → CS 301,
  and every step uses it.
* **Vacant seats:** ML-2-A, ML-2-C, ML-2-E, MC-2-F and MC-2-H (`[plan] keep_empty`). They are planned but never assigned,
  and they show gray in the charts.
* **Accommodations:** `accommodations2.txt`, 5 students in **McCosh 60**. Accommodations take priority over the lefty list.
* As before: MC rows 11–13 are empty (overflow for late arrivals).

Result:
* 216 students: 209 in McCosh 50, 5 in McCosh 60, 2 in CS 301. 214 planned seats: 209 students + 5 vacant.
* Main floor 160, balcony 49 (the balcony is full). All 46 still-seated midterm-balcony students are on the main floor.
  3 students have the same seat as at the midterm.
* 23 front-list students are in main rows 2–4 (26 on the lists: 1 is in McCosh 60 and 2 are in CS 301).
* 11 left-handed students are at 11 left-handed desks, and no one else is. Main row 1, MC rows 11–13
  and ML-12-D are empty. An independent check found no two adjacent seats used. 13 tests pass.
* Each change re-runs the seeded shuffle, so seats differ from the earlier drafts.
* The plan is not a subset of the midterm seats: the planner re-optimizes rows. Adam chose to keep it that way.

## Open questions / next

* "Mostly random": should students also avoid their midterm neighbors? (Today only 2 keep their seat.)
* Tests: add fake midterm-seat and front-list files to `data/sample/` so the shuffle can be tested publicly.

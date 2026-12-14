#!/usr/bin/env python3
"""Step 3 for the final: re-seat the midterm class -> students_seated.csv

    python exam/shuffle_midterm_final.py --data data/real --config exam/final_config.toml

Replaces assign_seats.py (run_pipeline.py picks it from [exam] assign). Reads <out>/students.csv and
<out>/exam_plan.csv (steps 1-2 with the final config), plus from the data directory the midterm
seats and the front lists named in [final]. Seats are drawn at random (seeded) subject to:

  * left-handed students get the plan's left-handed desks, and no one else sits at one;
  * front-list students sit in main-floor rows front_from_row, front_from_row+1, ... (as few rows as
    hold them; everyone else fills the rest of those rows). Other rooms (accommodations, early exam)
    take priority over the front lists. Names repeated in the lists are fine;
  * students who sat in the balcony at the midterm sit on the main floor (balcony_to_main);
  * everyone else is placed at random in the seats that are left;
  * planned seats listed in keep_empty stay unassigned (spares, e.g. for late arrivals).

Students are placed in nested pools (front rows within the main floor within the room), the most
constrained group first, so a random fill succeeds whenever the counts fit. Every rule is checked
again at the end. Also writes <out>/midterm_vs_final.csv (netid, midterm seat, final seat, flags).
"""
import csv, random, sys
import pandas as pd
from settings import args, load_config, other_rooms

def read_front_lists(paths, roster):
    """netids from the front lists; a netid not in the roster is recovered from the name if unique."""
    by_name = {}
    for r in roster.itertuples(): by_name.setdefault(f"{r.first} {r.last}".lower(), []).append(r.netid)
    ids, notes = [], []
    for path in paths:
        for i, line in enumerate(open(path, encoding="utf-8"), 1):
            s = line.split("#")[0].strip()
            if not s: continue
            netid, _, name = s.partition(" "); netid, name = netid.lower(), name.strip()
            if netid not in set(roster.netid):
                match = by_name.get(name.lower(), [])
                if len(match) != 1: sys.exit(f"ERROR: {path.name} line {i}: netid {netid} ({name}) is not in the roster")
                notes.append(f"{path.name} line {i}: netid {netid} not in roster; using {match[0]} ({name})")
                netid = match[0]
            ids.append(netid)
    return list(dict.fromkeys(ids)), notes

def read_midterm_seats(path):
    return {r["netid"].lower(): r["Seat"] for r in csv.DictReader(open(path, encoding="utf-8"))}

def front_rows(plan, from_row, n_left, n_other):
    """fewest main-floor rows from from_row on whose plan seats hold the front students."""
    main = plan[(plan.level == "Main") & (plan.row >= from_row)]
    for last in sorted(main.row.unique()):
        rows = main[main.row <= last]
        if rows.left_handed.sum() >= n_left and (~rows.left_handed).sum() >= n_other:
            return list(range(from_row, last + 1))
    sys.exit(f"ERROR: main floor rows {from_row}+ can't hold {n_left} left-handed and {n_other} other front students")

def fill(rng, students, pool, taken, label):
    """seat `students` in random free seats of `pool`; returns {netid: seat}."""
    free = [s for s in pool if s not in taken]
    if len(free) < len(students): sys.exit(f"ERROR: {len(students)} {label} students but only {len(free)} seats for them")
    rng.shuffle(free)
    out = dict(zip(students, free)); taken.update(out.values())
    return out

def check(st, plan, seat_of, front, balcony, front_seats, excluded):
    lh = set(plan[plan.left_handed].seat_id); main = set(plan[plan.level == "Main"].seat_id)
    seated = {n: s for n, s in seat_of.items() if s}
    room = st.netid[~st.Special.isin(other_rooms(load_config()))]
    assert set(seated) == set(room) and len(set(seated.values())) == len(seated), "everyone in the room, one seat each"
    assert set(seated.values()) <= set(plan.seat_id), "only planned seats"
    lefty = set(st.netid[st.Special == "Left"])
    assert all((seated[n] in lh) == (n in lefty) for n in seated), "left-handed desks for exactly the lefties"
    assert all(seated[n] in front_seats for n in front if n in seated), "front-list students in the front rows"
    assert all(seated[n] in main for n in balcony if n in seated), "midterm balcony students on the main floor"
    assert not set(seated.values()) & set(excluded), "excluded seats empty"

def main():
    a = args(__doc__.splitlines()[0]); cfg = load_config(); F = cfg["final"]
    rng = random.Random(cfg["exam"]["seed"])
    st = pd.read_csv(a.out / "students.csv", dtype=str, keep_default_na=False)
    full = pd.read_csv(a.out / "exam_plan.csv"); plan = full[full.exam_plan]
    keep_empty = cfg["plan"].get("keep_empty", [])
    if not set(keep_empty) <= set(plan.seat_id): sys.exit(f"ERROR: keep_empty seats not in the plan: {sorted(set(keep_empty) - set(plan.seat_id))}")
    plan = plan[~plan.seat_id.isin(keep_empty)]
    level = dict(zip(full.seat_id, full.level))
    mid = read_midterm_seats(a.data / F["midterm_seats"])
    front, notes = read_front_lists([a.data / f for f in F["front_lists"]], st)
    rooms = other_rooms(cfg); room_of = dict(zip(st.netid, st.Special.map(rooms)))
    accom, lefty = set(st.netid[st.Special.isin(rooms)]), set(st.netid[st.Special == "Left"])   # accom: not in the main room
    for n in front:
        if n in accom: notes.append(f"front-list student {n} takes the exam in {room_of[n]} (other rooms take priority over the front list)")
    front = [n for n in front if n not in accom]
    balcony = [n for n in st.netid if F.get("balcony_to_main") and level.get(mid.get(n, ""), "") == "Balcony" and n not in accom]
    new = [n for n in st.netid if n not in mid]

    rows = front_rows(plan, F["front_from_row"], sum(n in lefty for n in front), sum(n not in lefty for n in front))
    in_front = (plan.level == "Main") & plan.row.isin(rows)
    pools = {}   # (left-handed?, where) -> seat ids, nested: front within main within all
    for is_lh in (True, False):
        P = plan[plan.left_handed == is_lh]
        pools[is_lh, "front"] = list(P[in_front[P.index]].seat_id)
        pools[is_lh, "main"] = list(P[P.level == "Main"].seat_id)
        pools[is_lh, "all"] = list(P.seat_id)
    if len(lefty) != len(pools[True, "all"]):
        sys.exit(f"ERROR: plan has {len(pools[True, 'all'])} left-handed desks for {len(lefty)} left-handed students")
    taken, seat_of = set(), {n: "" for n in st.netid}
    for is_lh in (True, False):
        group = lambda ns: [n for n in ns if (n in lefty) == is_lh]
        f = group(front); b = group([n for n in balcony if n not in front])
        r = group([n for n in st.netid if n not in accom and n not in front and n not in balcony])
        kind = "left-handed" if is_lh else "other"
        for ns, where in ((f, "front"), (b, "main"), (r, "all")):
            seat_of.update(fill(rng, ns, pools[is_lh, where], taken, f"{kind} ({where})"))
    check(st, plan, seat_of, front, balcony, set(pools[True, "front"] + pools[False, "front"]), cfg["plan"].get("excluded_seats", []) + keep_empty)

    st["Seat"] = st.netid.map(seat_of)
    st.to_csv(a.out / "students_seated.csv", index=False)
    rep = pd.DataFrame(dict(netid=st.netid, midterm=st.netid.map(lambda n: mid.get(n, "")), final=st.Seat,
                            front=st.netid.isin(front), midterm_balcony=st.netid.isin(balcony), Special=st.Special))
    rep.to_csv(a.out / "midterm_vs_final.csv", index=False)

    lv = st.Seat.map(lambda s: level.get(s, "extra room"))
    for n in notes: print("NOTE:", n)
    print(f"seated {(st.Seat != '').sum()} students (seed {cfg['exam']['seed']}); " + ", ".join(f"{(st.Special == k).sum()} in {r}" for k, r in rooms.items()) + "; "
          f"{len(plan) - (st.Seat != '').sum()} other spare plan seat(s); kept empty: {', '.join(keep_empty) or 'none'}  -> {a.out / 'students_seated.csv'}")
    print(f"  main floor {(lv == 'Main').sum()}, balcony {(lv == 'Balcony').sum()}; "
          f"{len(balcony)} midterm-balcony students all on the main floor; {len(new)} not in the midterm file")
    print(f"  {len(front)} front-list students in main rows {rows[0]}-{rows[-1]} "
          f"({len(pools[True, 'front']) + len(pools[False, 'front'])} seats in those rows)")
    print(f"  {len(lefty)} left-handed students at left-handed desks; same seat as midterm: "
          f"{((rep.midterm == rep.final) & (rep.final != "")).sum()}; main floor -> balcony: {((lv == 'Balcony') & rep.midterm.map(lambda s: level.get(s) == 'Main')).sum()}")

if __name__ == "__main__":
    main()

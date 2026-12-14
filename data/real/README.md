# Real student data (never committed)

Everything in this directory except this README is ignored by git. Put the real inputs here:

| file | format |
|---|---|
| `enroll.txt` | one student per line: `YY/Last/First/Precept/netid/ID/` (e.g. `   30/Chang/Megan/P01/mc6311/913847339/`) |
| `accommodations.txt` | netids of students taking the exam in the extra room, one per line; `#` starts a comment |
| `lefty.txt` | netids of students who need a left-handed desk, one per line; `#` starts a comment |

**Fall 2026:** the midterm inputs are `enroll1.txt` and `accommodations1.txt` (renamed 2026-12-14), and
the final uses `enroll2.txt`, `accommodations2.txt`, `early.txt` (CS 301), `midterm_roster_seated.csv` and `final-front-*.txt`
with `--config exam/final_config.toml` (see `FINAL_EXAM_NOTES.md`). The default `exam_config.toml`
still expects `enroll.txt` / `accommodations.txt`, so for a new exam either use those names or set
`[inputs]` in the config; `tools/make_fake_data.py` also reads `enroll.txt` and `accommodations.txt`.

Then run `python run_pipeline.py --data data/real` (outputs go to `output/real/`, also ignored).
To refresh the fake sample data from these files: `python tools/make_fake_data.py --real data/real --out data/sample`.

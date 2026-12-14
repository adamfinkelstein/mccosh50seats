"""Shared paths, config loading and command-line handling for the exam scripts."""
import argparse, json, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))           # so `import common.charts` works when run as a script

CONFIG = ROOT / "exam" / "exam_config.toml"   # replaced by --config (see args)

def resolve(path):
    return Path(path) if Path(path).is_absolute() else ROOT / path

def load_config():
    return tomllib.load(open(CONFIG, "rb"))

def args(description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--data", default="data/sample", help="input directory (default: data/sample)")
    p.add_argument("--out", default=None, help="output directory (default: output/<name of data dir><out_suffix>)")
    p.add_argument("--config", default=None, help="exam config (default: exam/exam_config.toml)")
    a = p.parse_args()
    global CONFIG
    if a.config: CONFIG = resolve(a.config)
    a.data = resolve(a.data)
    a.out = resolve(a.out) if a.out else ROOT / "output" / (a.data.name + load_config()["exam"].get("out_suffix", ""))
    a.out.mkdir(parents=True, exist_ok=True)
    return a

def room_seats():
    import pandas as pd
    return pd.read_csv(ROOT / "room" / "seats.csv")

def other_rooms(cfg):
    """Special value -> room for students who take the exam outside the main room."""
    E = cfg["exam"]
    return {"Accom": E["extra_room"]} | ({"Early": E["early_room"]} if "early_room" in E else {})

def assigned_plan(out):
    """exam_plan.csv with keep_empty seats marked unused: the seats students actually get (charts, PDFs)."""
    import pandas as pd
    plan = pd.read_csv(out / "exam_plan.csv")
    plan.loc[plan.seat_id.isin(load_config()["plan"].get("keep_empty", [])), "exam_plan"] = False
    return plan

def room_geometry():
    return json.load(open(ROOT / "room" / "room_geometry.json"))

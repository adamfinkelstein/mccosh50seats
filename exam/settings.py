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

def room_geometry():
    return json.load(open(ROOT / "room" / "room_geometry.json"))

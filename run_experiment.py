"""Runs every test prompt automatically and saves a CSV for scoring.

Usage:
    python run_experiment.py          # run all 30 prompts
    python run_experiment.py 3        # quick test with only the first 3 prompts
"""
import csv
import json
import sys
from pathlib import Path

from config import VERSION, MODEL, WORLD_FILE, TOP_K
from llm_utils import generate
from lore import load_world, build_index
from prompts import build_messages
from retrieve import retrieve

LENGTH = 200


def main(limit=None):
    prompts = json.loads(Path("test_prompts.json").read_text(encoding="utf-8"))["prompts"]
    if limit:
        prompts = prompts[:limit]
    world = load_world(WORLD_FILE)
    col = build_index(world)
    inputs = {"genre": world["genre"], "setting": world["setting"], "length": LENGTH,
              "tone": "mysterious", "pov": "second person (you)"}
    Path("outputs").mkdir(exist_ok=True)
    path = Path("outputs") / f"results_{VERSION}.csv"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "trap", "action", "output", "seconds", "retrieval_seconds",
                    "retrieved facts", "contradiction (0 or 1)", "relevance (1-5)",
                    "creativity (1-5)", "notes"])
        for p in prompts:
            print(f"[{VERSION}] running {p['id']} ...")
            facts, rsecs = retrieve(col, world, p["action"], [], k=TOP_K)
            try:
                text, secs = generate(build_messages(inputs, [x["fact"] for x in facts], [], p["action"]), 0.8, LENGTH)
            except Exception as e:
                text, secs = f"ERROR: {e}", 0
            w.writerow([p["id"], p["trap"], p["action"], text, round(secs + rsecs, 2), rsecs,
                        " | ".join(x["fact"] for x in facts), "", "", "", ""])
            f.flush()
    print(f"Done. Open {path} in Excel and fill in the empty scoring columns. Model: {MODEL}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)

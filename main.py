import argparse
from orchestrator import Orchestrator
from utils import ensure_dirs, save_json
from pathlib import Path


def run(mode: str = "SIMULATE", input_path: str = "data/exceptions.csv"):
    ensure_dirs()
    orchestrator = Orchestrator(mode=mode)
    records = orchestrator.load_exceptions(input_path)
    print(f"Loaded {len(records)} exceptions.")
    results = orchestrator.process_all(records)
    out_file = Path("output/resolutions.json")
    save_json(out_file, results)
    print(f"Processed {len(results)} exceptions. Results saved to {out_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["SIMULATE", "REAL_LLM"], default="SIMULATE")
    parser.add_argument("--input", default="data/exceptions.csv")
    args = parser.parse_args()
    run(mode=args.mode, input_path=args.input)
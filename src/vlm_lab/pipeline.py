from __future__ import annotations

import argparse
from pathlib import Path

from .artifacts import generate_artifacts
from .benchmark import run_benchmark


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the full Prism benchmark and build submission artifacts."
    )
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--author", default="Aymane Er-Rachidi & Oussama Essalhi")
    parser.add_argument(
        "--analyze-only",
        action="store_true",
        help="Skip inference and rebuild artifacts from an existing predictions.csv.",
    )
    args = parser.parse_args()
    predictions = args.output / "predictions.csv"
    if not args.analyze_only:
        predictions = run_benchmark(args.config, args.output)
    if not predictions.is_file():
        raise SystemExit(f"Predictions not found: {predictions}")
    bundle = generate_artifacts(predictions, args.output, author=args.author)
    print(f"Submission bundle ready: {bundle}")


if __name__ == "__main__":
    main()

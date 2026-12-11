from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

from .datasets import load_manifest
from .domain import ExperimentCreate
from .images import load_local_image
from .inference import CaptionEngine

PREDICTION_FIELDS = [
    "image_id",
    "image_path",
    "references_json",
    "model_id",
    "precision",
    "caption",
    "latency_ms",
    "peak_vram_mb",
    "process_memory_mb",
]


def _package_version(name: str) -> str | None:
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def capture_environment() -> dict[str, Any]:
    environment: dict[str, Any] = {
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "platform": platform.platform(),
        "packages": {
            name: _package_version(name)
            for name in [
                "torch",
                "transformers",
                "accelerate",
                "bitsandbytes",
                "sacrebleu",
                "rouge-score",
                "vlm-lab",
            ]
        },
    }
    try:
        import torch

        environment["cuda_available"] = torch.cuda.is_available()
        environment["cuda_version"] = torch.version.cuda
        if torch.cuda.is_available():
            properties = torch.cuda.get_device_properties(0)
            environment["gpu"] = torch.cuda.get_device_name(0)
            environment["gpu_total_vram_mb"] = round(properties.total_memory / 1024**2, 2)
    except ImportError:
        environment["cuda_available"] = False
    try:
        environment["git_commit"] = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        environment["git_commit"] = None
    return environment


def load_config(config_path: Path) -> ExperimentCreate:
    config = ExperimentCreate.model_validate_json(config_path.read_text("utf-8"))
    manifest = Path(config.dataset_manifest).expanduser()
    if not manifest.is_absolute():
        project_root = config_path.resolve().parent.parent
        manifest = (project_root / manifest).resolve()
    return config.model_copy(update={"dataset_manifest": str(manifest)})


def completed_keys(predictions_path: Path) -> set[tuple[str, str, str]]:
    if not predictions_path.is_file():
        return set()
    with predictions_path.open("r", encoding="utf-8", newline="") as handle:
        return {
            (row["image_id"], row["model_id"], row["precision"])
            for row in csv.DictReader(handle)
            if row.get("image_id") and row.get("model_id") and row.get("precision")
        }


def build_run_contract(config: ExperimentCreate) -> dict[str, Any]:
    manifest = Path(config.dataset_manifest)
    return {
        "model_ids": config.model_ids,
        "precisions": [precision.value for precision in config.precisions],
        "sample_limit": config.sample_limit,
        "options": config.options.model_dump(mode="json"),
        "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
    }


def validate_resume(
    output_dir: Path,
    contract: dict[str, Any],
    environment: dict[str, Any],
) -> None:
    contract_path = output_dir / "run_contract.json"
    environment_path = output_dir / "environment.json"
    if contract_path.exists():
        previous_contract = json.loads(contract_path.read_text("utf-8"))
        if previous_contract != contract:
            raise RuntimeError(
                "The existing output belongs to a different benchmark contract. "
                "Use a new output directory."
            )
    if environment_path.exists():
        previous = json.loads(environment_path.read_text("utf-8"))
        previous_packages = previous.get("packages", {})
        current_packages = environment.get("packages", {})
        compared = {
            "gpu": (previous.get("gpu"), environment.get("gpu")),
            "cuda_version": (previous.get("cuda_version"), environment.get("cuda_version")),
            "torch": (previous_packages.get("torch"), current_packages.get("torch")),
            "transformers": (
                previous_packages.get("transformers"),
                current_packages.get("transformers"),
            ),
        }
        changed = [name for name, values in compared.items() if values[0] != values[1]]
        if changed:
            raise RuntimeError(
                "Resume environment changed for: "
                + ", ".join(changed)
                + ". Use the same environment or a new output directory."
            )


def append_prediction(path: Path, row: dict[str, Any]) -> None:
    write_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=PREDICTION_FIELDS)
        if write_header:
            writer.writeheader()
        writer.writerow(row)
        handle.flush()


def run_benchmark(
    config_path: Path,
    output_dir: Path,
    *,
    engine: CaptionEngine | None = None,
) -> Path:
    """Run a resumable benchmark and return the predictions CSV path."""
    config_path = config_path.resolve()
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    predictions_path = output_dir / "predictions.csv"
    active_engine = engine or CaptionEngine(cache_size=1)

    config = load_config(config_path)
    items = load_manifest(config.dataset_manifest, config.sample_limit)
    total = len(items) * len(config.model_ids) * len(config.precisions)
    done = completed_keys(predictions_path)
    environment = capture_environment()
    contract = build_run_contract(config)
    validate_resume(output_dir, contract, environment)

    (output_dir / "resolved_config.json").write_text(
        config.model_dump_json(indent=2), encoding="utf-8"
    )
    (output_dir / "run_contract.json").write_text(
        json.dumps(contract, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (output_dir / "environment.json").write_text(
        json.dumps(environment, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(f"Benchmark: {config.name}")
    print(f"Manifest: {config.dataset_manifest}")
    print(f"Progress: {len(done)}/{total} predictions already complete")

    try:
        for model_id in config.model_ids:
            for precision in config.precisions:
                pending = [
                    item for item in items if (item.image_id, model_id, precision.value) not in done
                ]
                if not pending:
                    print(f"SKIP {model_id}/{precision.value}: already complete")
                    continue

                # Warm-up is deliberately discarded so CUDA initialization does not bias latency.
                print(f"WARMUP {model_id}/{precision.value}")
                warmup_image = load_local_image(pending[0].image_path)
                active_engine.caption(warmup_image, model_id, precision, config.options)

                print(f"RUN {model_id}/{precision.value}: {len(pending)} images")
                for item in pending:
                    image = load_local_image(item.image_path)
                    result = active_engine.caption(image, model_id, precision, config.options)
                    append_prediction(
                        predictions_path,
                        {
                            "image_id": item.image_id,
                            "image_path": item.image_path,
                            "references_json": json.dumps(item.references, ensure_ascii=False),
                            "model_id": result.model_id,
                            "precision": result.precision.value,
                            "caption": result.caption,
                            "latency_ms": result.latency_ms,
                            "peak_vram_mb": result.peak_vram_mb,
                            "process_memory_mb": result.process_memory_mb,
                        },
                    )
                    done.add((item.image_id, model_id, precision.value))
                    count = len(done)
                    if count == total or count % 10 == 0:
                        print(f"Progress: {count}/{total} ({100 * count / total:.1f}%)")
    finally:
        active_engine.clear()

    print(f"Completed: {predictions_path}")
    return predictions_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a resumable lightweight-VLM benchmark.")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run_benchmark(args.config, args.output)


if __name__ == "__main__":
    main()

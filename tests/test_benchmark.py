import csv
import json

import pytest
from PIL import Image

from vlm_lab import benchmark
from vlm_lab.domain import CaptionResult


class FakeEngine:
    def __init__(self):
        self.calls = 0
        self.cleared = 0

    def caption(self, image, model_id, precision, options):
        self.calls += 1
        return CaptionResult(
            caption=f"caption {self.calls}",
            model_id=model_id,
            precision=precision,
            latency_ms=10 + self.calls,
            peak_vram_mb=100,
            process_memory_mb=200,
        )

    def clear(self):
        self.cleared += 1


def test_benchmark_is_warmed_checkpointed_and_resumable(tmp_path, monkeypatch):
    images = tmp_path / "images"
    images.mkdir()
    manifest = tmp_path / "manifest.csv"
    with manifest.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["image_id", "image_path", "references"])
        writer.writeheader()
        for index in range(2):
            path = images / f"{index}.jpg"
            Image.new("RGB", (16, 16), "blue").save(path)
            writer.writerow(
                {
                    "image_id": path.name,
                    "image_path": str(path),
                    "references": json.dumps([f"reference {index}"]),
                }
            )
    config = tmp_path / "config.json"
    config.write_text(
        json.dumps(
            {
                "name": "test",
                "dataset_manifest": str(manifest),
                "model_ids": ["blip-base"],
                "precisions": ["full"],
                "sample_limit": 2,
            }
        ),
        "utf-8",
    )
    monkeypatch.setattr(benchmark, "capture_environment", lambda: {"test": True})

    first_engine = FakeEngine()
    predictions = benchmark.run_benchmark(config, tmp_path / "run", engine=first_engine)
    assert first_engine.calls == 3  # one discarded warm-up + two measured predictions
    assert first_engine.cleared == 1
    assert len(list(csv.DictReader(predictions.open(encoding="utf-8")))) == 2

    second_engine = FakeEngine()
    benchmark.run_benchmark(config, tmp_path / "run", engine=second_engine)
    assert second_engine.calls == 0
    assert second_engine.cleared == 1
    assert len(list(csv.DictReader(predictions.open(encoding="utf-8")))) == 2


def test_resume_rejects_a_changed_contract(tmp_path, monkeypatch):
    manifest = tmp_path / "manifest.csv"
    image_path = tmp_path / "image.jpg"
    Image.new("RGB", (8, 8), "red").save(image_path)
    manifest.write_text(
        f'image_id,image_path,references\nimage.jpg,"{image_path}","[""red image""]"\n',
        "utf-8",
    )
    base = {
        "name": "test",
        "dataset_manifest": str(manifest),
        "model_ids": ["blip-base"],
        "precisions": ["full"],
        "sample_limit": 1,
    }
    config = tmp_path / "config.json"
    config.write_text(json.dumps(base), "utf-8")
    monkeypatch.setattr(benchmark, "capture_environment", lambda: {"packages": {}})
    benchmark.run_benchmark(config, tmp_path / "run", engine=FakeEngine())

    base["options"] = {"max_new_tokens": 20}
    config.write_text(json.dumps(base), "utf-8")
    with pytest.raises(RuntimeError, match="different benchmark contract"):
        benchmark.run_benchmark(config, tmp_path / "run", engine=FakeEngine())

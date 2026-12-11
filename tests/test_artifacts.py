import csv
import json

import pytest
from PIL import Image

from vlm_lab.artifacts import generate_artifacts, load_predictions, write_qualitative_review
from vlm_lab.benchmark import PREDICTION_FIELDS


def test_submission_artifacts_are_generated(tmp_path):
    pytest.importorskip("matplotlib")
    pptx = pytest.importorskip("pptx")
    pypdf = pytest.importorskip("pypdf")
    image_path = tmp_path / "image.jpg"
    Image.new("RGB", (64, 48), "green").save(image_path)
    predictions = tmp_path / "predictions.csv"
    configurations = [
        ("blip-base", "full"),
        ("blip-base", "int8"),
        ("blip-base", "int4"),
        ("git-base", "full"),
        ("git-base", "int8"),
        ("git-base", "int4"),
    ]
    with predictions.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=PREDICTION_FIELDS)
        writer.writeheader()
        for image_index in range(2):
            for config_index, (model_id, precision) in enumerate(configurations):
                writer.writerow(
                    {
                        "image_id": f"image-{image_index}.jpg",
                        "image_path": str(image_path),
                        "references_json": json.dumps(["a green image"]),
                        "model_id": model_id,
                        "precision": precision,
                        "caption": f"a green image {config_index}",
                        "latency_ms": 20 + config_index,
                        "peak_vram_mb": 500 - config_index * 20,
                        "process_memory_mb": 1000,
                    }
                )
    (tmp_path / "environment.json").write_text(
        json.dumps({"gpu": "Test GPU", "cuda_version": "test", "python": "3.13"}), "utf-8"
    )

    bundle = generate_artifacts(predictions, tmp_path, author="Test Author")

    expected = [
        "metrics.csv",
        "metrics.json",
        "recommendation.json",
        "quality_vs_vram.png",
        "latency_boxplot.png",
        "qualitative_grid.png",
        "qualitative_review.csv",
        "lora_captions_review_required.jsonl",
        "Prism_rapport_final.pdf",
        "Prism_soutenance_10min.pptx",
        "SPEAKER_NOTES.md",
    ]
    assert all((tmp_path / name).is_file() for name in expected)
    assert bundle.is_file()
    assert len(pypdf.PdfReader(tmp_path / "Prism_rapport_final.pdf").pages) == 7
    assert len(pptx.Presentation(tmp_path / "Prism_soutenance_10min.pptx").slides) == 8

    review_path = tmp_path / "qualitative_review.csv"
    with review_path.open("r", encoding="utf-8", newline="") as handle:
        review_rows = list(csv.DictReader(handle))
    review_rows[0]["error_category"] = "object"
    review_rows[0]["reviewed"] = "true"
    with review_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(review_rows[0]))
        writer.writeheader()
        writer.writerows(review_rows)

    write_qualitative_review(load_predictions(predictions), tmp_path)
    with review_path.open("r", encoding="utf-8", newline="") as handle:
        preserved = list(csv.DictReader(handle))[0]
    assert preserved["error_category"] == "object"
    assert preserved["reviewed"] == "true"

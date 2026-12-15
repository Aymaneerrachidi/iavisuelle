from __future__ import annotations

import argparse
import csv
import json
import textwrap
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any

from .metrics import summarize


def load_predictions(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        row["references"] = json.loads(row.pop("references_json"))
        for field in ["latency_ms", "peak_vram_mb", "process_memory_mb"]:
            row[field] = float(row[field]) if row.get(field) not in {None, ""} else None
    return rows


def write_metrics(rows: list[dict[str, Any]], output_dir: Path) -> list[dict[str, Any]]:
    metrics = [item.model_dump(mode="json") for item in summarize(rows)]
    (output_dir / "metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    if metrics:
        with (output_dir / "metrics.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(metrics[0]))
            writer.writeheader()
            writer.writerows(metrics)
    return metrics


def select_configuration(metrics: list[dict[str, Any]]) -> dict[str, Any]:
    if not metrics:
        raise ValueError("No metrics are available.")
    quality_rows = [row for row in metrics if row.get("bleu4") is not None]
    if quality_rows:
        best_quality = max(float(row["bleu4"]) for row in quality_rows)
        candidates = [row for row in quality_rows if float(row["bleu4"]) >= best_quality - 1.0]
        selected = min(
            candidates,
            key=lambda row: (
                float(row["peak_vram_mb"] or float("inf")),
                float(row["mean_latency_ms"]),
            ),
        )
        rule = "Highest BLEU-4; within one point, choose the lowest peak VRAM."
    else:
        selected = min(metrics, key=lambda row: float(row["mean_latency_ms"]))
        rule = "Quality metrics unavailable; choose the lowest mean latency."
    return {"selection_rule": rule, "selected": selected}


def _configuration_label(row: dict[str, Any]) -> str:
    return f"{row['model_id']} / {row['precision']}"


def create_plots(
    rows: list[dict[str, Any]], metrics: list[dict[str, Any]], output_dir: Path
) -> None:
    import matplotlib.pyplot as plt

    colors = {"blip-base": "#315efb", "git-base": "#f26b5e"}
    markers = {"full": "o", "int8": "s", "int4": "^"}

    figure, axis = plt.subplots(figsize=(9, 5.5))
    for metric in metrics:
        if metric.get("bleu4") is None or metric.get("peak_vram_mb") is None:
            continue
        axis.scatter(
            metric["peak_vram_mb"],
            metric["bleu4"],
            color=colors.get(metric["model_id"], "#101a2b"),
            marker=markers.get(metric["precision"], "o"),
            s=100,
        )
        axis.annotate(
            _configuration_label(metric),
            (metric["peak_vram_mb"], metric["bleu4"]),
            xytext=(6, 6),
            textcoords="offset points",
            fontsize=8,
        )
    axis.set_title("Compromis qualité-mémoire")
    axis.set_xlabel("VRAM de pic (Mo) — plus bas est meilleur")
    axis.set_ylabel("BLEU-4 — plus haut est meilleur")
    axis.grid(alpha=0.2)
    figure.tight_layout()
    figure.savefig(output_dir / "quality_vs_vram.png", dpi=200)
    plt.close(figure)

    grouped: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        if row["latency_ms"] is not None:
            grouped[_configuration_label(row)].append(float(row["latency_ms"]))
    labels = list(grouped)
    figure, axis = plt.subplots(figsize=(10, 5.5))
    axis.boxplot([grouped[label] for label in labels], tick_labels=labels, showfliers=False)
    axis.set_title("Distribution des latences après warm-up")
    axis.set_ylabel("Latence (ms)")
    axis.tick_params(axis="x", rotation=25)
    axis.grid(axis="y", alpha=0.2)
    figure.tight_layout()
    figure.savefig(output_dir / "latency_boxplot.png", dpi=200)
    plt.close(figure)


def ranked_image_ids(rows: list[dict[str, Any]]) -> list[str]:
    captions: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        captions[row["image_id"]].add(row["caption"].strip().lower())
    return sorted(captions, key=lambda image_id: (-len(captions[image_id]), image_id))


def create_qualitative_grid(rows: list[dict[str, Any]], output_dir: Path) -> None:
    import matplotlib.pyplot as plt
    from PIL import Image

    by_image: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_image[row["image_id"]].append(row)
    selected_ids = ranked_image_ids(rows)[:6]
    if not selected_ids:
        return

    figure, axes = plt.subplots(len(selected_ids), 2, figsize=(13, 3.3 * len(selected_ids)))
    if len(selected_ids) == 1:
        axes = [axes]
    for row_index, image_id in enumerate(selected_ids):
        sample_rows = sorted(
            by_image[image_id], key=lambda row: (row["model_id"], row["precision"])
        )
        image = Image.open(sample_rows[0]["image_path"]).convert("RGB")
        axes[row_index][0].imshow(image)
        axes[row_index][0].axis("off")
        axes[row_index][0].set_title(image_id, fontsize=9)

        reference = sample_rows[0]["references"][0] if sample_rows[0]["references"] else "—"
        lines = [f"Référence : {reference}", ""]
        for prediction in sample_rows:
            lines.append(f"{_configuration_label(prediction)}")
            lines.append(f"  {prediction['caption']}")
        axes[row_index][1].axis("off")
        axes[row_index][1].text(
            0,
            1,
            "\n".join(textwrap.fill(line, width=72) for line in lines),
            va="top",
            fontsize=8.5,
            family="sans-serif",
        )
    figure.suptitle("Exemples présentant le plus de désaccord entre configurations", fontsize=14)
    figure.tight_layout(rect=(0, 0, 1, 0.98))
    figure.savefig(output_dir / "qualitative_grid.png", dpi=180)
    plt.close(figure)


def write_qualitative_review(rows: list[dict[str, Any]], output_dir: Path) -> None:
    by_image: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_image[row["image_id"]].append(row)
    configurations = sorted({_configuration_label(row) for row in rows})
    fields = ["image_id", "image_path", "reference", *configurations]
    fields.extend(["error_category", "severity_0_to_3", "reviewer_notes", "reviewed"])
    review_path = output_dir / "qualitative_review.csv"
    previous: dict[str, dict[str, str]] = {}
    if review_path.exists():
        with review_path.open("r", encoding="utf-8", newline="") as handle:
            previous = {row["image_id"]: row for row in csv.DictReader(handle)}
    with review_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for image_id in ranked_image_ids(rows)[:30]:
            image_rows = by_image[image_id]
            record: dict[str, Any] = {
                "image_id": image_id,
                "image_path": image_rows[0]["image_path"],
                "reference": image_rows[0]["references"][0],
                "error_category": "",
                "severity_0_to_3": "",
                "reviewer_notes": "",
                "reviewed": "false",
            }
            for prediction in image_rows:
                record[_configuration_label(prediction)] = prediction["caption"]
            if image_id in previous:
                for field in ["error_category", "severity_0_to_3", "reviewer_notes", "reviewed"]:
                    record[field] = previous[image_id].get(field, record[field])
            writer.writerow(record)


def write_lora_export(
    rows: list[dict[str, Any]], recommendation: dict[str, Any], output_dir: Path
) -> None:
    selected = recommendation["selected"]
    chosen_rows = [
        row
        for row in rows
        if row["model_id"] == selected["model_id"] and row["precision"] == selected["precision"]
    ]
    with (output_dir / "lora_captions_review_required.jsonl").open("w", encoding="utf-8") as handle:
        for row in chosen_rows:
            handle.write(
                json.dumps(
                    {
                        "file_name": row["image_id"],
                        "image_path": row["image_path"],
                        "text": row["caption"],
                        "source_model": row["model_id"],
                        "precision": row["precision"],
                        "needs_human_review": True,
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )


def create_bundle(output_dir: Path) -> Path:
    bundle = output_dir / "prism_submission_bundle.zip"
    included_suffixes = {".csv", ".json", ".jsonl", ".png", ".pdf", ".pptx", ".md"}
    with zipfile.ZipFile(bundle, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(output_dir.iterdir()):
            if path == bundle or path.suffix.lower() not in included_suffixes:
                continue
            archive.write(path, path.name)
    return bundle


def generate_artifacts(
    predictions_path: Path,
    output_dir: Path,
    *,
    author: str = "Aymane Er-Rachidi & Oussama Essalhi",
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = load_predictions(predictions_path)
    metrics = write_metrics(rows, output_dir)
    recommendation = select_configuration(metrics)
    (output_dir / "recommendation.json").write_text(
        json.dumps(recommendation, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    create_plots(rows, metrics, output_dir)
    create_qualitative_grid(rows, output_dir)
    write_qualitative_review(rows, output_dir)
    write_lora_export(rows, recommendation, output_dir)

    from .deliverables import build_defense_deck, build_report_pdf, write_speaker_notes

    build_report_pdf(output_dir, author=author)
    build_defense_deck(output_dir, author=author)
    write_speaker_notes(output_dir)
    return create_bundle(output_dir)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate submission artifacts from predictions.")
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--author", default="Aymane Er-Rachidi & Oussama Essalhi")
    args = parser.parse_args()
    bundle = generate_artifacts(args.predictions, args.output, author=args.author)
    print(f"Bundle: {bundle}")


if __name__ == "__main__":
    main()

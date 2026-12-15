# Final runbook — from GPU to submission

This is the shortest reliable route to the finished project. Use one Colab runtime with a Tesla T4 or better. The output directory is on Google Drive so an interrupted runtime does not erase completed predictions.

## 1. Open a GPU runtime

In Colab: **Runtime → Change runtime type → T4 GPU**.

## 2. Clone, install and mount Drive

```python
from google.colab import drive
drive.mount("/content/drive")

!git clone https://github.com/Aymaneerrachidi/iavisuelle.git /content/iavisuelle
%cd /content/iavisuelle
%pip install -q -e ".[ml,data,report]"
```

If the repository already exists:

```python
!git -C /content/iavisuelle pull --ff-only
%cd /content/iavisuelle
%pip install -q -e ".[ml,data,report]"
```

## 3. Prepare Flickr8k

```python
!python data/download_flickr8k.py --output data/processed --test-size 1000 --seed 42
```

Expected: 8,091 detected images, 8,091 paired images and 1,000 test images.

## 4. Run the smoke test

```python
!python -m vlm_lab.pipeline \
  --config configs/benchmark_smoke.json \
  --output /content/drive/MyDrive/prism-vlm/smoke \
  --author "Aymane Er-Rachidi & Oussama Essalhi"
```

This produces 12 predictions: 2 images × 2 models × 3 precisions. Do not start the final run until all six configurations complete.

## 5. Run the final experiment

```python
!python -m vlm_lab.pipeline \
  --config configs/benchmark_full.json \
  --output /content/drive/MyDrive/prism-vlm/final \
  --author "Aymane Er-Rachidi & Oussama Essalhi"
```

The run writes each prediction immediately. If Colab disconnects, repeat steps 1–3 and run the same command again. Existing `(image, model, precision)` keys are skipped.

Expected total: **3,000 predictions**.

## 6. Human qualitative review

Open `qualitative_review.csv` from the final directory. Review all 30 rows and fill:

- `error_category`: `none`, `object`, `action`, `counting`, `spatial`, `attribute`, `text`, `other`;
- `severity_0_to_3`: 0 correct, 1 minor, 2 meaningful, 3 serious;
- `reviewer_notes`;
- `reviewed`: `true`.

The automatically generated LoRA JSONL is deliberately named `lora_captions_review_required.jsonl`. It must not be treated as ground truth before review.

## 7. Rebuild after review if needed

```python
!python -m vlm_lab.pipeline \
  --config configs/benchmark_full.json \
  --output /content/drive/MyDrive/prism-vlm/final \
  --author "Aymane Er-Rachidi & Oussama Essalhi" \
  --analyze-only
```

## 8. Download the submission bundle

Download:

```text
/content/drive/MyDrive/prism-vlm/final/prism_submission_bundle.zip
```

It contains predictions, metrics, figures, environment metadata, the report PDF, defense PowerPoint, speaker notes, review sheet and LoRA-ready JSONL.

## 9. Files to commit

Commit lightweight final evidence:

- `metrics.csv` and `metrics.json`;
- `recommendation.json`;
- the three PNG figures;
- completed `qualitative_review.csv`;
- report PDF;
- PowerPoint and speaker notes;
- optionally the predictions CSV if GitHub accepts its size.

Never commit model weights, Flickr8k images, cache directories or secrets.


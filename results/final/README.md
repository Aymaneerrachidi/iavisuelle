# Final benchmark evidence

This directory contains the reproducible output of the final Tesla T4 run completed on 15 December 2026.

- 500 deterministic Flickr8k images;
- BLIP Base and GIT Base;
- FP16, INT8 and INT4;
- 3,000 predictions in total;
- one discarded warm-up per model/precision pair;
- 30 human-reviewed disagreement cases.

The selected configuration is **BLIP Base INT4** under the preregistered rule: choose the highest BLEU-4, then, within one BLEU point, choose the lowest peak VRAM. It reaches BLEU-4 20.898 with 240.53 MB peak VRAM.

Reproducibility files:

- `run_contract.json` fixes models, precisions, generation options and manifest hash;
- `environment.json` records the Tesla T4, CUDA and package versions;
- `resolved_config.json` records the final experiment configuration;
- `predictions.csv` contains every auditable prediction;
- `metrics.csv` and `metrics.json` contain the six aggregates;
- `qualitative_review.csv` contains the 30 human reviews.

The LoRA-oriented JSONL remains explicitly marked `review_required`; generated captions must not be treated as ground truth without validation.

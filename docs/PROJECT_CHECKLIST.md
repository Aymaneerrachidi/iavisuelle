# Project completion checklist

## Engineering — complete

- [x] Versioned API, dashboard and validation
- [x] BLIP Base and GIT Base adapters
- [x] FP16, INT8 and INT4 configuration
- [x] Persistent experiment jobs and CSV runner
- [x] Warm-up exclusion and resumable checkpoints
- [x] Strict run-contract and environment checks
- [x] Automated metrics, figures and LoRA export
- [x] Automated seven-page report and eight-slide deck
- [x] Tests, typing, lint, local verification, Docker and packaging

## GPU evidence — requires Colab

- [x] Run 12-prediction smoke matrix
- [x] Run 3,000-prediction final matrix
- [x] Verify six rows in `metrics.csv`
- [x] Download `prism_submission_bundle.zip`

## Human work — cannot be automated honestly

- [x] Review 30 rows in `qualitative_review.csv`
- [x] Confirm BLIP Base INT4 as the final recommendation
- [ ] Proofread the generated PDF and PowerPoint
- [ ] Record the live demo video
- [ ] Rehearse the ten-minute defense

## Final repository

- [x] Copy lightweight final artifacts into `results/final/`
- [ ] Add the video URL to `demo/video.md`
- [x] Update README with measured headline numbers
- [x] Commit and push final evidence
- [x] Remove GitHub Actions at the team's request
- [ ] Create release tag `v1.0.0`


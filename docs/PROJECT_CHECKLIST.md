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
- [x] Tests, typing, lint, CI, Docker and packaging

## GPU evidence — requires Colab

- [ ] Run 12-prediction smoke matrix
- [ ] Run 3,000-prediction final matrix
- [ ] Verify six rows in `metrics.csv`
- [ ] Download `prism_submission_bundle.zip`

## Human work — cannot be automated honestly

- [ ] Review 30 rows in `qualitative_review.csv`
- [ ] Confirm or revise the automatic recommendation
- [ ] Proofread the generated PDF and PowerPoint
- [ ] Record the live demo video
- [ ] Rehearse the ten-minute defense

## Final repository

- [ ] Copy lightweight final artifacts into `results/final/`
- [ ] Add the video URL to `demo/video.md`
- [ ] Update README with measured headline numbers
- [ ] Commit and push final evidence
- [ ] Confirm GitHub Actions is green
- [ ] Create release tag `v1.0.0`


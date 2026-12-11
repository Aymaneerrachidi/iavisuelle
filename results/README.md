# Résultats

Ce dossier contient uniquement les artefacts légers destinés au rapport : figures, tableaux CSV agrégés et exemples visuels. Les sorties brutes sont écrites dans `results/runs/` et ignorées par Git.

Ne publiez pas de chiffres avant d’avoir exécuté `configs/benchmark_full.json` sur le même GPU et vérifié le manifeste SHA-256. Le projet ne fournit aucun résultat inventé.

Le pipeline final écrit automatiquement :

- `predictions.csv` (checkpoint et reprise) ;
- `metrics.csv` / `metrics.json` ;
- `quality_vs_vram.png`, `latency_boxplot.png`, `qualitative_grid.png` ;
- `qualitative_review.csv` (30 exemples à annoter humainement) ;
- `lora_captions_review_required.jsonl` ;
- `Prism_rapport_final.pdf` ;
- `Prism_soutenance_10min.pptx` et `SPEAKER_NOTES.md` ;
- `prism_submission_bundle.zip`.

Voir `docs/FINAL_RUNBOOK.md` pour les commandes Colab exactes.


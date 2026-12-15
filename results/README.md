# Résultats

Ce dossier contient les artefacts destinés au rapport : figures, tableaux CSV, exemples visuels et preuves reproductibles. Les résultats du benchmark final validé sont versionnés dans [`final/`](final/).

Le benchmark final a été exécuté le 15 décembre 2026 sur une Tesla T4 : 500 images × deux modèles × trois précisions, soit 3 000 prédictions. Le manifest SHA-256, l’environnement logiciel et le contrat d’exécution sont conservés dans `final/`.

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


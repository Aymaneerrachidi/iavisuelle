# Dossier de preuves pour la remise

Ce document relie chaque exigence du sujet à une preuve vérifiable dans le dépôt.

## 1. Dépôt GitHub organisé et suivi

**Preuves :**

- dépôt public : <https://github.com/Aymaneerrachidi/iavisuelle> ;
- code réutilisable dans `src/vlm_lab/` ;
- notebooks numérotés dans `notebooks/` ;
- paramètres versionnés dans `configs/` ;
- résultats finaux dans `results/final/` ;
- rapport dans `report/` et soutenance dans `presentation/` ;
- tests dans `tests/`, commandes de vérification locale et modèles d'issues dans `.github/ISSUE_TEMPLATE/` ;
- journal daté dans [`PROJECT_LOG.md`](PROJECT_LOG.md).

Commande de vérification :

```bash
git log --oneline --decorate --date=short --format="%ad %h %s"
```

## 2. Modèle exécutable sous la limite de 12 Go

Le benchmark a été exécuté sur Google Colab avec une Tesla T4. Les six configurations utilisent bien moins que 12 Go : le maximum mesuré est **522,46 Mo de VRAM** pour BLIP FP16. La configuration recommandée, BLIP INT4, atteint **240,53 Mo**.

**Preuves :**

- environnement : [`../results/final/environment.json`](../results/final/environment.json) ;
- métriques : [`../results/final/metrics.csv`](../results/final/metrics.csv) ;
- configuration : [`../configs/benchmark_full.json`](../configs/benchmark_full.json) ;
- notebook de démonstration : [`../notebooks/05_demo.ipynb`](../notebooks/05_demo.ipynb).

## 3. Évaluation chiffrée et exemples visuels

Le protocole compare BLIP Base et GIT Base en FP16, INT8 et INT4 sur les mêmes 500 images Flickr8k, soit **3 000 prédictions**. Il mesure BLEU-4, ROUGE-L, latence moyenne/p95 et VRAM de pic.

**Preuves :**

- prédictions brutes : [`../results/final/predictions.csv`](../results/final/predictions.csv) ;
- tableau agrégé : [`../results/final/metrics.csv`](../results/final/metrics.csv) ;
- compromis qualité/mémoire : [`../results/final/quality_vs_vram.png`](../results/final/quality_vs_vram.png) ;
- distribution des latences : [`../results/final/latency_boxplot.png`](../results/final/latency_boxplot.png) ;
- exemples comparés : [`../results/final/qualitative_grid.png`](../results/final/qualitative_grid.png) ;
- 30 cas revus humainement : [`../results/final/qualitative_review.csv`](../results/final/qualitative_review.csv).

## 4. Petite démonstration interactive

L'application FastAPI permet de charger une image, choisir BLIP ou GIT, choisir la précision et générer une légende avec la latence et la mémoire mesurées. Elle inclut aussi la création d'expériences et l'export CSV.

**Preuves :**

- notebook Colab prêt à lancer : [`../notebooks/05_demo.ipynb`](../notebooks/05_demo.ipynb) ;
- interface web : `src/vlm_lab/web/` ;
- API : [`../src/vlm_lab/api.py`](../src/vlm_lab/api.py) ;
- scénario d'enregistrement : [`../demo/RECORDING_CHECKLIST.md`](../demo/RECORDING_CHECKLIST.md).

## 5. Rapport et soutenance

- source LaTeX : [`../report/rapport_final.tex`](../report/rapport_final.tex) ;
- rapport final compilé de **7 pages** : [`../report/Prism_rapport_final.pdf`](../report/Prism_rapport_final.pdf) ;
- soutenance de **8 diapositives / 10 minutes** : [`../presentation/Prism_soutenance_10min.pptx`](../presentation/Prism_soutenance_10min.pptx) ;
- notes chronométrées : [`../presentation/SPEAKER_NOTES.md`](../presentation/SPEAKER_NOTES.md).

## Résultat principal à annoncer

> Sur 500 images Flickr8k, BLIP INT4 conserve une qualité comparable à BLIP FP16 (BLEU-4 20,898 contre 20,716) tout en réduisant la VRAM de pic de 54,0 %, de 522,46 à 240,53 Mo. Il constitue donc le meilleur compromis qualité-mémoire observé.

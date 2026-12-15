# Prism — benchmark de VLMs légers

Prism est une plateforme reproductible qui compare deux modèles vision-langage de légendage d’images — **BLIP Base** et **GIT Base** — en pleine précision, 8 bits et 4 bits. Le projet mesure simultanément la qualité des légendes, la latence, la RAM et la VRAM, puis conserve chaque expérience dans SQLite pour la rendre vérifiable et exportable.

> Projet 7 · IA générative visuelle · Option A : produire des légendes exploitables pour documenter ou préparer un jeu LoRA.

## Résultats finaux — Tesla T4

Le benchmark final contient **3 000 prédictions** : 500 images Flickr8k identiques pour deux modèles et trois précisions. Chaque image possède cinq légendes humaines de référence. Les six configurations ont été exécutées sur une Tesla T4 avec le même décodage (`num_beams=3`, 40 nouveaux tokens maximum) et un warm-up exclu des mesures.

| Modèle | Précision | BLEU-4 ↑ | ROUGE-L ↑ | Latence moyenne (ms) ↓ | p95 (ms) ↓ | VRAM pic (Mo) ↓ |
|---|---|---:|---:|---:|---:|---:|
| BLIP Base | FP16 | 20,716 | 50,007 | 195,09 | 287,81 | 522,46 |
| BLIP Base | INT8 | **21,713** | **50,710** | 628,01 | 875,22 | 323,76 |
| BLIP Base | INT4 | 20,898 | 50,637 | 272,01 | 398,94 | **240,53** |
| GIT Base | FP16 | 13,689 | 44,202 | **158,39** | **226,12** | 387,80 |
| GIT Base | INT8 | 13,853 | 44,131 | 681,54 | 985,60 | 283,97 |
| GIT Base | INT4 | 14,400 | 45,013 | 256,51 | 388,57 | 238,28 |

**Recommandation : BLIP Base INT4.** Par rapport à BLIP FP16, cette configuration réduit la VRAM de pic de **54,0 %** (522,46 → 240,53 Mo) tout en conservant une qualité comparable (+0,18 point BLEU-4 et +0,63 point ROUGE-L). BLIP INT8 obtient le meilleur BLEU-4, mais il est 3,2 fois plus lent en moyenne et consomme davantage de VRAM que BLIP INT4.

Les sorties vérifiables sont dans [`results/final/`](results/final/), le [rapport LaTeX](report/rapport_final.tex), le [rapport PDF](report/Prism_rapport_final.pdf) et la [présentation professionnelle](presentation/Prism_soutenance_10min.pptx).

## Conformité au sujet

- dépôt GitHub structuré et journal de projet daté ;
- modèles fonctionnels sur Colab avec un pic maximal mesuré de 522,46 Mo, très inférieur à 12 Go ;
- évaluation chiffrée sur 3 000 prédictions et trois figures finales ;
- démonstration interactive FastAPI lançable depuis `notebooks/05_demo.ipynb` ;
- rapport de sept pages et soutenance chronométrée de dix minutes.

La correspondance détaillée entre chaque exigence et ses fichiers de preuve est dans [`docs/SUBMISSION_EVIDENCE.md`](docs/SUBMISSION_EVIDENCE.md).

## Ce qui en fait un projet d’ingénierie

- backend FastAPI versionné avec validation des entrées et erreurs normalisées ;
- moteur d’inférence à chargement paresseux et cache borné pour ne pas saturer le GPU ;
- jobs de benchmark asynchrones, persistants, annulables et récupérés proprement après redémarrage ;
- matrice contrôlée `2 modèles × 3 précisions × N images` ;
- métriques BLEU-4, ROUGE-L, latence moyenne/p95, RAM et VRAM de pic ;
- frontend responsive same-origin, export CSV et inspection des prédictions ;
- tests unitaires, tests de contrat API, vérification locale, Docker et configuration Colab/Kaggle ;
- documentation données, modèle, éthique et rapport académique.

## Architecture

```text
Image / manifest
      │
      ▼
FastAPI ── validation ──► ExperimentRunner ──► CaptionEngine
   │                            │                    │
   │                            ▼                    ├─ BLIP Base
   ├─ dashboard             SQLite WAL              └─ GIT Base
   ├─ OpenAPI                   │                         │
   └─ export CSV ◄──────────────┴──── métriques ◄─────────┘
```

Le worker est volontairement limité à un thread par défaut : plusieurs chargements concurrents de modèles quantifiés rendraient les mesures VRAM non comparables et risqueraient un OOM sur un GPU 12 Go.

## Installation locale

Prérequis : Python 3.10–3.13. Pour les modes 8/4 bits, utiliser de préférence Python 3.11 sous Linux avec un GPU NVIDIA CUDA (Colab ou Kaggle recommandé).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -e ".[ml,dev,data]"
copy .env.example .env   # Windows
# cp .env.example .env   # Linux/macOS
python data/download_flickr8k.py
vlm-lab --reload
```

Ouvrir <http://127.0.0.1:8000>. La documentation OpenAPI est disponible sur <http://127.0.0.1:8000/docs>.

Sur CPU, l’inférence `full` fonctionne en float32. Les modes `int8` et `int4` retournent volontairement une erreur explicite : ils nécessitent CUDA et bitsandbytes.

## Exécuter le protocole

1. Préparer Flickr8k avec `python data/download_flickr8k.py`.
2. Lancer le serveur puis ouvrir la section **Construire la matrice**.
3. Commencer par 10 images et pleine précision (`configs/benchmark_quick.json`).
4. Sur un GPU 12 Go, lancer 500 images avec les six combinaisons (`configs/benchmark_full.json`).
5. Garder constants le GPU, le manifest, `num_beams=3` et `max_new_tokens=40`.
6. Exporter le CSV depuis le détail de l’expérience et produire les figures du rapport.

Pour le benchmark final résilient aux déconnexions Colab, utiliser le runner autonome :

```bash
pip install -e ".[ml,data,report]"
python -m vlm_lab.pipeline \
  --config configs/benchmark_full.json \
  --output results/final \
  --author "Aymane Er-Rachidi & Oussama Essalhi"
```

Chaque prédiction est écrite immédiatement. Relancer la même commande reprend le travail sans dupliquer les lignes. Le warm-up de chaque combinaison modèle/précision est exécuté mais exclu des mesures. Le guide complet est dans [`docs/FINAL_RUNBOOK.md`](docs/FINAL_RUNBOOK.md).

Exemple API :

```bash
curl -X POST http://127.0.0.1:8000/api/v1/experiments \
  -H "Content-Type: application/json" \
  --data @configs/benchmark_quick.json
```

## Endpoints

| Méthode | Route | Rôle |
|---|---|---|
| `GET` | `/api/v1/health` | état du service |
| `GET` | `/api/v1/models` | registre des modèles et précisions |
| `POST` | `/api/v1/caption` | légende une image validée |
| `POST` | `/api/v1/experiments` | crée un benchmark asynchrone |
| `GET` | `/api/v1/experiments` | historique persistant |
| `GET` | `/api/v1/experiments/{id}/metrics` | agrégats qualité/coût |
| `GET` | `/api/v1/experiments/{id}/predictions` | sorties auditables |
| `POST` | `/api/v1/experiments/{id}/cancel` | annulation coopérative |
| `GET` | `/api/v1/experiments/{id}/export.csv` | export brut |

Les erreurs ont toujours la forme `{"error": "…", "code": "…", "details": null}`. Les traces serveur et réponses des fournisseurs ne sont jamais exposées au client.

## Mesures et interprétation

- **BLEU-4** mesure le recouvrement de n-grammes avec les cinq références ; il pénalise fortement les paraphrases valides.
- **ROUGE-L** mesure la plus longue sous-séquence commune ; il est un peu plus souple sur la formulation.
- **Latence p95** représente un cas lent réaliste, après chargement du modèle.
- **VRAM de pic** est mesurée par PyTorch pendant la génération.
- **RAM processus** est relevée après chaque inférence.

Le chargement initial n’est pas inclus dans la latence de génération, mais la mémoire du modèle l’est. Comparer les configurations sur le même matériel ; ne pas comparer directement un run CPU et un run GPU.

## Qualité, sécurité et limites

- uploads limités à 10 Mo et 25 Mpx, décodés et vérifiés par Pillow ;
- seuls JPEG, PNG et WebP sont acceptés ;
- les manifests doivent rester sous `data/processed` ;
- aucun secret ni poids n’est commité ;
- cache limité à un modèle pour respecter le budget VRAM ;
- SQLite convient à une instance de laboratoire, pas à plusieurs serveurs distribués ;
- les légendes peuvent contenir des erreurs, biais ou attributs sensibles inventés : elles ne doivent pas servir de vérité terrain sans revue humaine.

Voir [docs/ETHICS.md](docs/ETHICS.md), [docs/MODEL_CARD.md](docs/MODEL_CARD.md) et [docs/DATASET_CARD.md](docs/DATASET_CARD.md).

## Tests et livraison

```bash
ruff check .
pytest --cov=vlm_lab --cov-report=term-missing
python -m compileall src
docker build -t prism-vlm-lab .
```

Les tests n’installent ni ne téléchargent les poids : le moteur d’inférence est remplacé par un faux déterministe au niveau du contrat.

## Structure du dépôt

```text
configs/     paramètres versionnés
data/        téléchargement et fiche des données
demo/        guide et script de démonstration
docs/        cartes, éthique et décisions techniques
notebooks/   parcours Colab/Kaggle numéroté
report/      source LaTeX, notes Markdown et rapport PDF final de sept pages
results/     prédictions, métriques, figures et revue humaine finales
presentation/ PowerPoint de huit diapositives et notes de soutenance
src/         API, worker, inférence, métriques et frontend
tests/       tests unitaires et de contrat
```

## Références

- [BLIP Base — carte officielle Hugging Face](https://huggingface.co/Salesforce/blip-image-captioning-base)
- [GIT Base — carte officielle Hugging Face](https://huggingface.co/microsoft/git-base)
- [Flickr8k — copie Kaggle utilisée par le script](https://www.kaggle.com/datasets/adityajn105/flickr8k)

## Licence

Le code est sous licence MIT. Les modèles et données conservent leurs propres licences ; consultez les cartes correspondantes avant toute redistribution.


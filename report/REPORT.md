# Prism : impact de la quantification sur deux VLMs légers de légendage

**Projet 7 — IA générative visuelle**  
Réalisé par : Aymane Er-Rachidi et Oussama Essalhi

Encadrant : Elhassouni Mohamed · Année universitaire : 2026–2027

> Le rapport final professionnel est écrit en LaTeX dans [`rapport_final.tex`](rapport_final.tex) et compilé dans [`Prism_rapport_final.pdf`](Prism_rapport_final.pdf). Tous les chiffres ci-dessous proviennent du benchmark final versionné dans `results/final/`.

## Résumé

Ce projet étudie le compromis entre qualité linguistique et coût d’inférence de petits modèles vision-langage. Nous comparons BLIP Base et GIT Base sur un sous-ensemble déterministe de 500 images Flickr8k, en pleine précision, 8 bits et 4 bits. La plateforme Prism exécute les six configurations selon un protocole identique, conserve chaque prédiction et mesure BLEU-4, ROUGE-L, latence et mémoire. L’objectif n’est pas de désigner un modèle universellement meilleur, mais d’identifier la configuration la plus efficace sous une contrainte de 12 Go de VRAM. **BLIP Base INT4 est le meilleur compromis observé : sa VRAM baisse de 54,0 % par rapport à BLIP FP16, sans perte de qualité agrégée.**

## 1. Problématique

Les modèles vision-langage associent un encodeur visuel et un décodeur textuel afin de produire une description d’image. Ils peuvent automatiser l’annotation d’un corpus destiné à l’entraînement d’une LoRA texte-image, mais leur déploiement reste contraint par la mémoire GPU. La quantification réduit la précision numérique des poids et rend les modèles plus accessibles ; elle peut aussi modifier la sortie discrète du décodeur, parfois à partir de faibles variations de logits.

Notre question de recherche est : **dans quelle mesure le passage de la pleine précision à 8 puis 4 bits réduit-il le coût de BLIP Base et GIT Base sans dégrader de manière importante leurs légendes sur Flickr8k ?**

Hypothèses : (H1) 8 bits réduit nettement la VRAM avec une perte faible de BLEU/ROUGE ; (H2) 4 bits maximise le gain mémoire mais produit davantage d’erreurs qualitatives ; (H3) le modèle dominant en qualité n’est pas nécessairement celui qui offre le meilleur compromis qualité-latence.

## 2. État de l’art et modèles

BLIP combine un encodeur visuel et un décodeur de texte préentraînés avec des objectifs d’alignement image-texte. La variante Base utilisée compte environ 247 millions de paramètres. GIT formule plusieurs tâches vision-langage comme une génération autorégressive conditionnée par des tokens visuels ; la variante Base compte environ 177 millions de paramètres.

Nous utilisons les poids publics `Salesforce/blip-image-captioning-base` et `microsoft/git-base` sans fine-tuning. Ce choix isole l’impact de la quantification et respecte la consigne de ne pas affiner complètement un VLM. La quantification bitsandbytes est appliquée au chargement : INT8 pour le mode 8 bits, NF4 avec calcul float16 pour le mode 4 bits. Le mode « pleine précision » utilise float16 sur GPU.

## 3. Données et protocole

Flickr8k contient environ 8 000 images avec cinq légendes humaines en anglais par image. Le script de préparation regroupe ces cinq références, trie les identifiants, applique une permutation déterministe avec la seed 42, puis écrit un manifest de test dont l’empreinte SHA-256 est conservée. Nous sélectionnons les 500 premières images du manifest pour le benchmark final.

Les six configurations partagent exactement les mêmes images et paramètres : beam search de taille 3, maximum 40 nouveaux tokens, température 1, aucune adaptation. L’exécution a lieu sur une **Tesla T4 de 14,56 Go**, avec CUDA 13.0, PyTorch 2.14.1 et Transformers 4.57.6. Un seul worker GPU est utilisé. Le modèle peut rester en cache entre deux images ; la latence rapportée exclut donc le téléchargement et le chargement initial, mais la mémoire comprend les poids chargés.

### 3.1 Métriques

BLEU-4 compare les n-grammes de la légende aux cinq références ; ROUGE-L mesure leur plus longue sous-séquence commune. Ces métriques favorisent le recouvrement lexical et sous-estiment certaines paraphrases correctes. Nous ajoutons la latence moyenne et p95, la VRAM de pic et la longueur moyenne des sorties. L’analyse qualitative classe au moins 30 erreurs : objet, action, comptage, relation spatiale, attribut de personne et texte visible.

### 3.2 Reproductibilité

Les configurations JSON, le hash du manifest, chaque prédiction et la version de l’API sont conservés. Les gros fichiers et poids restent hors Git. Le backend valide les images, rend les erreurs structurées et persiste les runs dans SQLite. Les tests de contrat remplacent les poids par un moteur déterministe : la vérification locale reste rapide et ne dépend pas de Hugging Face.

## 4. Résultats

| Modèle | Précision | BLEU-4 ↑ | ROUGE-L ↑ | Latence p95 (ms) ↓ | VRAM pic (Mo) ↓ |
|---|---|---:|---:|---:|---:|
| BLIP Base | FP16 | 20,716 | 50,007 | 287,81 | 522,46 |
| BLIP Base | INT8 | 21,713 | 50,710 | 875,22 | 323,76 |
| BLIP Base | INT4 | 20,898 | 50,637 | 398,94 | 240,53 |
| GIT Base | FP16 | 13,689 | 44,202 | 226,12 | 387,80 |
| GIT Base | INT8 | 13,853 | 44,131 | 985,60 | 283,97 |
| GIT Base | INT4 | 14,400 | 45,013 | 388,57 | 238,28 |

**Figure 1.** Qualité en fonction de la VRAM — `../results/final/quality_vs_vram.png`.

**Figure 2.** Distribution des latences — `../results/final/latency_boxplot.png`.

**Figure 3.** Six exemples comparés — `../results/final/qualitative_grid.png`.

Par rapport à BLIP FP16, INT4 réduit la VRAM de pic de 54,0 % et augmente légèrement BLEU-4 de 0,18 point. INT8 réduit la VRAM de 38,0 % et obtient le meilleur BLEU-4, mais sa latence moyenne est multipliée par 3,2. Pour GIT, INT4 réduit la VRAM de 38,6 %, améliore BLEU-4 de 0,71 point et reste plus lent que FP16. Ces écarts de qualité modestes doivent être lus avec la revue humaine, pas comme une preuve de supériorité sémantique.

## 5. Discussion

H1 est partiellement confirmée : INT8 réduit la VRAM sans perte de qualité moyenne, mais augmente fortement la latence. H2 est confirmée pour le gain mémoire, mais les métriques agrégées ne montrent pas de dégradation systématique en INT4. H3 est confirmée : BLIP INT8 obtient le meilleur BLEU-4, alors que BLIP INT4 offre le compromis retenu grâce à sa VRAM nettement plus faible. La revue humaine de 30 cas de désaccord montre surtout des erreurs d’action et d’objet, ce qui confirme qu’une faible variation moyenne peut masquer des erreurs sémantiques importantes.

La comparaison a quatre limites. Premièrement, les métriques lexicales ne mesurent pas directement la fidélité visuelle. Deuxièmement, Flickr8k est petit, ancien et anglophone. Troisièmement, un seul GPU ne permet pas de généraliser les latences à tout matériel. Enfin, les modèles ont des tailles et préentraînements différents ; l’étude compare des systèmes réels, pas uniquement deux architectures contrôlées.

## 6. Éthique et usages

Une légende automatique peut halluciner un objet ou attribuer à tort un âge, un genre, une origine ou une intention. Pour l’annotation d’un corpus LoRA, Prism doit servir de pré-annotation : un humain valide ou corrige chaque phrase. Les sorties concernant des personnes sont examinées en priorité. Les images et poids gardent leurs licences d’origine et ne sont pas redistribués dans le dépôt.

## 7. Conclusion

Prism transforme une comparaison de modèles en expérience reproductible : données figées, matrice de précision, mesures qualité/coût, prédictions auditables et interface de démonstration. **BLIP Base INT4** offre le meilleur compromis observé sous la contrainte de 12 Go : BLEU-4 20,898, ROUGE-L 50,637, latence moyenne 272,01 ms et VRAM de pic 240,53 Mo. Une extension naturelle consisterait à ajouter CLIPScore, une évaluation humaine en aveugle et un troisième VLM récent, tout en conservant le même contrat expérimental.

## Références

1. Li et al., *BLIP: Bootstrapping Language-Image Pre-training*, ICML 2022.
2. Wang et al., *GIT: A Generative Image-to-text Transformer for Vision and Language*, 2022.
3. Hodosh et al., *Framing Image Description as a Ranking Task*, JAIR 2013.
4. Papineni et al., *BLEU: a Method for Automatic Evaluation of Machine Translation*, ACL 2002.
5. Lin, *ROUGE: A Package for Automatic Evaluation of Summaries*, 2004.

